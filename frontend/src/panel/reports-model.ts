/** The Reports page's pure parts: grouping, statistics and time formats. Tested without a browser. */

export interface Phase {
  kind: string;
  start: number;
  seconds: number;
  device?: string;
  name?: string;
  result?: string;
  [key: string]: unknown;
}

/** What a device's status said for a stretch of the run (seconds from its start). */
export interface LaneSegment {
  start: number;
  end: number;
  value: string;
  group: string;
}
/** When a device locked onto its video or audio signal: ms from the start of the run. */
export interface LaneLock {
  kind: "video" | "audio";
  ms: number;
  value: string;
  entity_id: string;
  /** It had locked before the run began (the device was on already) */
  already?: boolean;
  /** From a trace of a run recorded before the markers: the time is to a tenth of a second */
  approx?: boolean;
}

export interface Lane {
  device: string;
  name: string;
  entity_id: string;
  segments: LaneSegment[];
  /** When the run switched the device on (seconds into the run); null: it was on already. Missing in lanes of build .35. */
  sent?: number | null;
  locks?: LaneLock[];
  /** The lock kinds that had not happened when the run was recorded ("audio": no stream played) */
  waiting?: string[];
}

export type LaneColor = "off" | "standby" | "busy" | "idle" | "on" | "error" | "unavailable";

/**
 * The colour of a status on the time line: off red, standby grey, warming / starting / shutting down yellow,
 * idle blue, on green. The device's own word decides standby and idle (a profile counts both as off or on);
 * the rest follows the group the profile puts the word in.
 */
export function laneColor(value: string | null | undefined, group: string | null | undefined): LaneColor {
  const word = String(value ?? "").trim().toLowerCase();
  if (word === "unavailable" || word === "") return "unavailable";
  // "unknown" is a state like any other, unless the profile counts the device as on while it is available (the
  // Lumagen's sensor says "unknown" for a moment as it comes up, and that is on)
  if (word === "unknown") return group === "on" ? "on" : "unavailable";
  if (word === "standby") return "standby";
  if (word === "idle") return "idle";
  switch (group) {
    case "on":
      return "on";
    case "starting":
    case "stopping":
      return "busy";
    case "off":
      return "off";
    case "error":
      return "error";
    default:
      return "unavailable";
  }
}

/** "37,412 ms" (with a ~ when it is only known to a tenth of a second); "before the run" when it had locked already. */
export function lockTime(lock: LaneLock, locale = "en", already = "before the run"): string {
  if (lock.already) return already;
  return `${lock.approx ? "~" : ""}${lock.ms.toLocaleString(locale)} ms`;
}

/** When a lane first said "on" (seconds into the run), or null. */
export function laneOnAt(lane: Lane): number | null {
  const seg = lane.segments.find((s) => laneColor(s.value, s.group) === "on");
  return seg ? seg.start : null;
}

/**
 * How long a device took from the moment it was switched on until its status said on, or null when that is
 * not known: it was on already (``sent`` null), it never said on, or the lane was recorded without ``sent``.
 */
export function laneTook(lane: Lane): number | null {
  const on = laneOnAt(lane);
  if (on === null || lane.sent === null || lane.sent === undefined) return null;
  return Math.max(0, Math.round((on - lane.sent) * 10) / 10);
}

export interface Run {
  id?: string;
  at: string;
  room: string;
  room_name: string;
  activity: string;
  activity_name: string;
  mode: "start" | "stop";
  from?: string;
  from_name?: string;
  seconds: number;
  result: "ok" | "warning" | "error" | "cancelled";
  error?: string;
  warnings?: string[];
  phases: Phase[];
  /** What each device's status said during the run, for the time line (runs from build 2026.11.28 on) */
  lanes?: Lane[];
  /** How far the lanes were recorded (seconds from the start): a start is followed until every device is on and every lock has happened */
  recorded?: number;
}

/**
 * How long a run took: for a start that was followed to the end (``recorded``), until every device said on and
 * every video lock had happened (the audio lock waits for something to play, so it is left out); else the time
 * its own steps took. A failed run keeps its own time.
 */
export function runSeconds(run: Run): number {
  if (run.mode !== "start" || run.recorded === undefined || !run.lanes?.length || (run.result !== "ok" && run.result !== "warning")) {
    return run.seconds;
  }
  const on = run.lanes.map((lane) => laneOnAt(lane) ?? 0);
  const video = run.lanes.flatMap((lane) => (lane.locks ?? []).filter((k) => k.kind === "video").map((k) => k.ms / 1000));
  return Math.round(Math.max(run.seconds, ...on, ...video) * 10) / 10;
}

export interface DeviceEvent {
  at: string;
  /** on / off: the device's own time; picture / signal: how long a check took to pass */
  direction: "on" | "off" | "picture" | "signal";
  seconds: number;
  result: string;
  name?: string;
  room_name?: string;
  activity_name?: string;
  value?: string;
  slow?: boolean;
  /** The entity a picture or signal check watched */
  source?: string;
  /** The device was on already: counted from the start of the check, not from switching it on */
  warm?: boolean;
}

export interface Stats {
  count: number;
  typical: number | null;
  fastest: number | null;
  slowest: number | null;
  last: number | null;
  /** Spread of the good times: slowest minus fastest */
  spread: number | null;
  failed: number;
}

/** Count, median, fastest, slowest and last of the good times; failures counted apart. */
export function stats(values: { seconds: number; ok: boolean }[]): Stats {
  const good = values.filter((v) => v.ok).map((v) => v.seconds);
  const sorted = [...good].sort((a, b) => a - b);
  const mid = sorted.length >> 1;
  const typical = sorted.length ? (sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2) : null;
  return {
    count: values.length,
    typical: typical === null ? null : Math.round(typical * 10) / 10,
    fastest: sorted.length ? sorted[0] : null,
    slowest: sorted.length ? sorted[sorted.length - 1] : null,
    last: good.length ? good[good.length - 1] : null,
    spread: sorted.length ? Math.round((sorted[sorted.length - 1] - sorted[0]) * 10) / 10 : null,
    failed: values.length - good.length,
  };
}

/** Runs grouped by room, activity, start or stop (and the activity a start switched from), oldest first. */
export function runGroups(runs: Run[]): { key: string; runs: Run[] }[] {
  const groups = new Map<string, Run[]>();
  for (const run of runs) {
    const key = [run.room, run.activity, run.mode, run.mode === "start" ? run.from ?? "" : ""].join("|");
    groups.set(key, [...(groups.get(key) ?? []), run]);
  }
  return [...groups.entries()].map(([key, list]) => ({ key, runs: list }));
}

/** A run counts as good when it finished (with or without warnings). */
export const runOk = (run: Run) => run.result === "ok" || run.result === "warning";

/** 20261128-204617: a time as the browser shows it (local), for a file name. */
export function fileStamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso.replace(/[^0-9]/g, "").slice(0, 14);
  const two = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}${two(d.getMonth() + 1)}${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}${two(d.getSeconds())}`;
}

/**
 * The name of an exported report. One run: the time that run began (local time, as Reports shows it), not the
 * time of the export: ``easy-av-control-report-run-20261128-204617.json``. Several runs: ``multi``, how many and
 * the time of the oldest and the newest.
 */
export function exportFileName(runs: Pick<Run, "at">[], only?: Pick<Run, "at">): string {
  if (only) return `easy-av-control-report-run-${fileStamp(only.at)}.json`;
  const times = runs.map((r) => r.at).filter(Boolean).sort();
  const range = times.length ? `-${fileStamp(times[0])}-to-${fileStamp(times[times.length - 1])}` : "";
  return `easy-av-control-report-multi-${runs.length}-runs${range}.json`;
}

/** "8.4 s", "1:05", "12:30". */
export function duration(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined || !Number.isFinite(seconds)) return "–";
  if (seconds < 60) return `${Math.round(seconds * 10) / 10} s`;
  const s = Math.round(seconds);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

/** How far a time is from the typical one, as a signed percentage ("+42 %"), or "" when close. */
export function deviation(seconds: number, typical: number | null): string {
  if (!typical || typical <= 0) return "";
  const pct = Math.round(((seconds - typical) / typical) * 100);
  return Math.abs(pct) < 10 ? "" : `${pct > 0 ? "+" : ""}${pct} %`;
}
