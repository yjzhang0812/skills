#!/usr/bin/env node
// One command installs this catalog and every upstream skill in .claude-plugin/marketplace.json.
//
//   npx -y github:yjzhang0812/skills -g            install all of it for your user
//   npx -y github:yjzhang0812/skills -g -a claude-code universal
//                                                  the same copy, plus a Claude Code symlink to it
//   npx -y github:yjzhang0812/skills --only unslop install one entry (repeatable; `self` is this repo)
//   npx -y github:yjzhang0812/skills --help        print the calls and run nothing
//
// Each call is `npx -y skills add <target> <your flags>`. Your flags pass through unchanged, plus
// `-y` unless you said yes (the CLI's overwrite prompt would stall an unattended run) and
// `-a universal` unless your agents already cover it (without `universal` the named agents each get
// their own copy instead of a symlink to the one under ~/.agents/skills, and with no `-a` at all the
// CLI installs to every agent it knows).
// A failed call does not stop the next one: the run ends with the failures listed, exit 1.
//
// Node only, no dependencies: it runs before anything is installed.

import { readFileSync } from "node:fs";
import { spawn } from "node:child_process";

const AGENT_FLAGS = ["-a", "--agent"];
const YES_FLAGS = ["-y", "--yes", "--all"];

function die(message) {
  console.error(`install: ${message}`);
  process.exit(1);
}

function readManifest(name) {
  const url = new URL(`../.claude-plugin/${name}`, import.meta.url);
  try {
    return JSON.parse(readFileSync(url, "utf8"));
  } catch (error) {
    die(`.claude-plugin/${name}: ${error.message.replace(/\s*\n\s*/g, " ")}`);
  }
}

/** `owner/repo` for this repository, from plugin.json's repository URL. */
function repoCoordinate() {
  const repository = readManifest("plugin.json").repository ?? "";
  const match = /github\.com[/:]([^/]+\/[^/.]+)/.exec(repository);
  if (match === null) die("plugin.json: repository must be a github.com URL");
  return match[1];
}

/** Every upstream entry of the marketplace as { name, target }, in file order. */
function upstreamSkills() {
  const plugins = readManifest("marketplace.json").plugins;
  if (!Array.isArray(plugins)) die("marketplace.json: plugins must be an array");
  const upstream = [];
  for (const entry of plugins) {
    const source = entry?.source;
    if (typeof source !== "object" || source === null) continue; // this repository's own catalog
    if (source.source !== "git-subdir") {
      die(`marketplace.json: ${entry.name}: only git-subdir upstream sources can be installed here`);
    }
    const url = String(source.url).replace(/^https:\/\/github\.com\//, "").replace(/\.git$/, "");
    upstream.push({ name: String(entry.name), target: `${url}/${source.path}` });
  }
  return upstream;
}

/** What a repeatable option was given: every argument after each occurrence, up to the next flag. */
function flagValues(flags, names) {
  const values = [];
  for (let i = 0; i < flags.length; i++) {
    if (!names.includes(flags[i])) continue;
    while (i + 1 < flags.length && flags[i + 1] !== "" && !flags[i + 1].startsWith("-")) values.push(flags[++i]);
  }
  return values;
}

/**
 * The flags every call carries: yours, then `-y` unless you said yes, then `-a universal` unless
 * your agents already cover it. `universal` is the ~/.agents/skills copy every other agent's
 * symlink points at; naming an agent without it gives that agent a copy of its own instead.
 */
function callFlags(flags) {
  const call = [...flags];
  if (!flags.some((flag) => YES_FLAGS.includes(flag))) call.push("-y");
  const agents = flagValues(flags, AGENT_FLAGS);
  const covered = flags.includes("--all") || agents.includes("universal") || agents.includes("*");
  if (!covered) call.push("-a", "universal");
  return call;
}

/** The --only values, pulled out of the flags so they never reach the CLI. */
function takeOnly(argv) {
  const only = [];
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--only") {
      while (i + 1 < argv.length && !argv[i + 1].startsWith("-")) only.push(argv[++i].toLowerCase());
      continue;
    }
    rest.push(argv[i]);
  }
  return { only, rest };
}

function run(command, args) {
  return new Promise((resolve) => {
    const child = spawn(command, args, { stdio: "inherit" });
    child.on("error", (error) => resolve({ error }));
    child.on("close", (status) => resolve({ status }));
  });
}

const argv = process.argv.slice(2);
const help = argv.includes("--help");
const { only, rest } = takeOnly(argv.filter((flag) => flag !== "--help"));
const coordinate = repoCoordinate();
const upstream = upstreamSkills();

const known = new Set(["self", ...upstream.map(({ name }) => name)]);
for (const name of only) {
  if (!known.has(name)) die(`--only ${name}: not an entry here (${[...known].join(", ")})`);
}

const wanted = only.length === 0 ? undefined : new Set(only);
const targets = [
  ...(wanted === undefined || wanted.has("self") ? [coordinate] : []),
  ...upstream.filter(({ name }) => wanted === undefined || wanted.has(name)).map(({ target }) => target),
];

const flags = callFlags(rest);
const failures = [];
for (const target of targets) {
  const args = ["-y", "skills", "add", target, ...flags];
  console.log(["npx", ...args].join(" "));
  if (help) continue;
  const result = await run("npx", args);
  if (result.error) {
    die(result.error.code === "ENOENT" ? "npx is not on PATH; install Node.js first" : result.error.message);
  }
  if (result.status !== 0) failures.push({ target, status: result.status });
}

if (failures.length > 0) {
  console.error(`install: ${failures.length} of ${targets.length} skills add calls failed`);
  for (const { target, status } of failures) console.error(`  ${target}: exit ${status}`);
  process.exitCode = 1;
}
