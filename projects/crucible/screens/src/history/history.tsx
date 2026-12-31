import { type ReactNode, useEffect, useState } from "react";
import { Heading, Pager, Tabs } from "interface";
import type { Door } from "../door.ts";
import { civArt, mapArt } from "../melee/art.ts";
import type { History, Past } from "../values.ts";
import { Statistics } from "./statistics.tsx";
import "../parts/reward.css";
import "./history.css";

/* The rows of a page. A page that has fewer shows the rest as empty places, so nothing moves. */
const ROWS = 8;
const TABS = [
  { id: "melee", name: "Grand Melee" },
  { id: "statistics", name: "Statistics" },
] as const;

function Line({ past }: { past: Past }): ReactNode {
  const map = mapArt(past.art);
  return (
    <li className={past.won ? "past won" : "past lost"}>
      {map === undefined ? <span /> : <img className="past-map" src={map} alt="" />}
      <div className="past-text">
        <h2 title={past.name}>{past.name}</h2>
        <p title={past.about}>{past.about}</p>
      </div>
      <b className="past-end">{past.won ? "Victory" : "Defeat"}</b>
      <span className="past-marks">
        {past.marks.map(({ name, art, down }, at) => {
          const said = down ? `${name}, beaten` : `${name}, stood`;
          const picture = civArt(art);
          // Two enemies can have one civilization.
          return <img key={`${at} ${name}`} className={down ? "" : "stood"} src={picture} alt={said} title={said} />;
        })}
      </span>
      <span className="past-pay">
        <i className="reward-glory" aria-hidden="true" />
        <span className="unseen">Glory</span>
        {past.glory}
      </span>
      <span className="past-pay">
        <i className="reward-shard" aria-hidden="true" />
        <span className="unseen">Shards</span>
        {past.shards}
      </span>
      <span className="past-pay">
        {past.items === "" ? null : (
          <>
            <i className="reward-item" />
            <span className="past-item" title={past.items}>
              {past.items}
            </span>
          </>
        )}
      </span>
    </li>
  );
}

function Battles({ battles }: { battles: readonly Past[] }): ReactNode {
  const [asked, setPage] = useState(0);
  const pages = Math.max(1, Math.ceil(battles.length / ROWS));
  const page = Math.min(asked, pages - 1);
  const shown = battles.slice(page * ROWS, (page + 1) * ROWS);
  return (
    <>
      <ul className="history" aria-label="Battles">
        {shown.map((past, at) => (
          <Line key={battles.length - page * ROWS - at} past={past} />
        ))}
        {Array.from({ length: ROWS - shown.length }, (_, at) => (
          <li key={`empty ${at}`} className="no-past" aria-hidden="true" />
        ))}
      </ul>
      <Pager page={page} pages={pages} onPage={setPage} />
    </>
  );
}

function Totals({ history }: { history: History | null }): ReactNode {
  return (
    <span className="past-totals">
      <b className="past-count">{history?.won ?? ""}</b>
      <span className="past-kept">{history?.kept ?? ""}</span>
    </span>
  );
}

/* The history of the open save, as it is when the page is shown. */
function useHistory(door: Pick<Door, "history">): { history: History | null; failed: string } {
  const [state, setState] = useState<{ history: History | null; failed: string }>({ history: null, failed: "" });
  useEffect(() => {
    door.history().then(
      (history) => setState({ history, failed: "" }),
      (error: unknown) => setState({ history: null, failed: error instanceof Error ? error.message : String(error) }),
    );
  }, [door]);
  return state;
}

export function HistoryPage({ door }: { door: Pick<Door, "history"> }): ReactNode {
  const { history, failed } = useHistory(door);
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("melee");
  return (
    <>
      <Heading title="History" about="Every battle of this save, the latest first.">
        <Totals history={history} />
      </Heading>
      <Tabs label="History" tabs={TABS} open={tab} onOpen={setTab} />
      {failed === "" ? null : <p role="alert">{failed}</p>}
      {tab === "melee" ? (
        <Battles battles={history?.battles ?? []} />
      ) : (
        <Statistics groups={history?.statistics ?? []} />
      )}
    </>
  );
}
