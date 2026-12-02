/** Reports: statistics, grouping and formats. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { deviation, duration, exportFileName, fileStamp, laneColor, laneOnAt, laneTook, lockTime, runGroups, runSeconds, stats, type Lane, type Run } from "../src/panel/reports-model";

test("stats use only the good times; failures are counted", () => {
  const s = stats([
    { seconds: 10, ok: true },
    { seconds: 30, ok: true },
    { seconds: 20, ok: true },
    { seconds: 99, ok: false },
  ]);
  assert.deepEqual(s, { count: 4, typical: 20, fastest: 10, slowest: 30, last: 20, spread: 20, failed: 1 });
  assert.equal(stats([]).typical, null);
});

test("runs are grouped by room, activity, mode and where a start came from", () => {
  const run = (activity: string, mode: "start" | "stop", from?: string) =>
    ({ room: "r", activity, mode, from, at: "", seconds: 1, result: "ok", phases: [] }) as unknown as Run;
  const groups = runGroups([run("tv", "start"), run("tv", "start", "movie"), run("tv", "start"), run("tv", "stop")]);
  assert.deepEqual(groups.map((g) => g.runs.length), [2, 1, 1]);
});

test("durations and deviations read well", () => {
  assert.equal(duration(8.43), "8.4 s");
  assert.equal(duration(65), "1:05");
  assert.equal(duration(null), "–");
  assert.equal(deviation(30, 20), "+50 %");
  assert.equal(deviation(21, 20), "");
  assert.equal(deviation(10, 20), "-50 %");
});

test("a status is coloured: off red, standby grey, warming yellow, idle blue, on green", () => {
  assert.equal(laneColor("off", "off"), "off");
  assert.equal(laneColor("standby", "off"), "standby");
  assert.equal(laneColor("warming", "starting"), "busy");
  assert.equal(laneColor("initializing", "starting"), "busy");
  assert.equal(laneColor("cooling", "stopping"), "busy");
  assert.equal(laneColor("idle", "on"), "idle");
  assert.equal(laneColor("on", "on"), "on");
  assert.equal(laneColor("No Source", "on"), "on", "a Lumagen word that counts as on");
  assert.equal(laneColor("error", "error"), "error");
  assert.equal(laneColor("unavailable", "off"), "unavailable");
  assert.equal(laneColor(null, "unknown"), "unavailable");
  assert.equal(laneColor("unknown", "on"), "on", "the Lumagen's sensor right after it is available");
  assert.equal(laneColor("unknown", "unknown"), "unavailable");
});

test("the time a device took is from switching it on until its status said on, not from the run's start", () => {
  const lane: Lane = {
    device: "shield", name: "Shield", entity_id: "media_player.shield", sent: 38.9,
    segments: [
      { start: 0, end: 40.6, value: "off", group: "off" },
      { start: 40.6, end: 54.2, value: "on", group: "on" },
    ],
  };
  assert.equal(laneOnAt(lane), 40.6);
  assert.equal(laneTook(lane), 1.7, "40.6 into the run, switched on at 38.9");
  const jvc: Lane = {
    device: "jvc", name: "JVC", entity_id: "sensor.jvc", sent: 0,
    segments: [
      { start: 0, end: 0.2, value: "standby", group: "off" },
      { start: 0.2, end: 36.8, value: "warming", group: "starting" },
      { start: 36.8, end: 54.2, value: "on", group: "on" },
    ],
  };
  assert.equal(laneTook(jvc), 36.8);
  assert.ok(laneTook(jvc)! > laneTook(lane)!, "the JVC took longer");
  assert.equal(laneTook({ ...jvc, sent: null }), null, "on already: nothing was sent");
  const old: Lane = { ...jvc };
  delete old.sent;
  assert.equal(laneTook(old), null, "a lane recorded without when it was switched on");
  assert.equal(laneTook({ ...jvc, segments: jvc.segments.slice(0, 2) }), null, "never said on");
});

test("a lock marker says the time in ms from the start of the run", () => {
  const lock = { kind: "video" as const, ms: 37412, value: "4k_4096_24", entity_id: "sensor.jvc_source_display" };
  assert.equal(lockTime(lock, "en"), "37,412 ms");
  assert.equal(lockTime({ ...lock, approx: true }, "en"), "~37,412 ms", "a time from an old trace is to a tenth of a second");
  assert.equal(lockTime({ ...lock, ms: 0, already: true }, "en", "before the run"), "before the run");
  assert.equal(lockTime({ ...lock, ms: 812 }, "en"), "812 ms");
});

test("an exported file is named by the run it holds, in local time, or says multi", () => {
  const at = "2026-11-29T03:46:17.998635+00:00";
  const d = new Date(at);
  const two = (n: number) => String(n).padStart(2, "0");
  const local = `${d.getFullYear()}${two(d.getMonth() + 1)}${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}${two(d.getSeconds())}`;
  assert.equal(fileStamp(at), local);
  assert.match(fileStamp(at), /^\d{8}-\d{6}$/);
  assert.equal(exportFileName([{ at }], { at }), `easy-av-control-report-run-${local}.json`, "one run: its own time");
  const runs = [{ at: "2026-11-29T19:16:08.387944+00:00" }, { at }, { at: "2026-11-27T21:01:16.870173+00:00" }];
  const name = exportFileName(runs);
  assert.match(name, /^easy-av-control-report-multi-3-runs-\d{8}-\d{6}-to-\d{8}-\d{6}\.json$/);
  assert.ok(name.indexOf(fileStamp("2026-11-27T21:01:16.870173+00:00")) < name.indexOf("-to-"), "oldest first");
  assert.ok(name.endsWith(`-to-${fileStamp("2026-11-29T19:16:08.387944+00:00")}.json`), "newest last");
  assert.equal(exportFileName([]), "easy-av-control-report-multi-0-runs.json");
});

test("a start's total runs until every device is on and every video lock happened", () => {
  const lane = (on: number, locks: { kind: "video" | "audio"; ms: number }[] = []): Lane =>
    ({ device: "d", name: "D", entity_id: "x", segments: [{ start: 0, value: "off", group: "off", end: on }, { start: on, value: "on", group: "on", end: 60 }], locks: locks.map((k) => ({ ...k, entity_id: "e", value: "v" })) }) as Lane;
  const run = { seconds: 13.8, mode: "start", result: "ok", recorded: 52.1, lanes: [lane(37.7, [{ kind: "video", ms: 37672 }]), lane(8), lane(16, [{ kind: "audio", ms: 52075 }])] } as unknown as Run;
  assert.equal(runSeconds(run), 37.7, "the audio lock waits for a stream and is left out");
  assert.equal(runSeconds({ ...run, result: "error" } as Run), 13.8, "a failed run keeps its own time");
  assert.equal(runSeconds({ ...run, recorded: undefined } as Run), 13.8, "not followed to the end");
  assert.equal(runSeconds({ ...run, mode: "stop" } as Run), 13.8);
});
