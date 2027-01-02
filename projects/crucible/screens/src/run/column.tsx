/* One battle of the run, as a column that can be picked to be read. */
import type { ReactNode } from "react";
import { PickCard } from "interface";
import { Emblem, MapPicture, RollSign } from "../parts/index.ts";
import { civArt, mapArt, rollArt } from "../melee/art.ts";
import type { RunBattle } from "../values.ts";

export function Column({
  battle,
  picked,
  onPick,
}: {
  battle: RunBattle;
  picked: boolean;
  onPick: () => void;
}): ReactNode {
  return (
    <div className={battle.won ? "stage-card won" : "stage-card"}>
      <PickCard tone={picked ? "marked" : "plain"} onPick={onPick}>
        <b className="stage-number">{battle.numeral}</b>
        <span className="stage-map">
          <MapPicture name={battle.map} art={mapArt(battle.map_art)} />
        </span>
        <span className="stage-name">{battle.map}</span>
        <span className="stage-signs">
          {battle.signs.map((sign) => (
            <RollSign
              key={sign.words}
              words={sign.words}
              arrow={sign.arrow}
              medal={sign.medal}
              art={rollArt(sign.art)}
            />
          ))}
        </span>
        <span className="stage-enemies">
          {battle.enemies.map((enemy) => (
            <span key={enemy.name} title={enemy.name}>
              <Emblem name={enemy.name} art={civArt(enemy.art)} />
            </span>
          ))}
        </span>
        <span className="stage-strips">
          {battle.boss === "" ? null : <i className="run-strip boss-strip">{battle.boss}</i>}
          {battle.curses.map((curse) => (
            <i key={curse.name} className="run-strip curse-strip" title={curse.text}>
              {curse.name}
            </i>
          ))}
        </span>
      </PickCard>
    </div>
  );
}
