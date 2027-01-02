// Made by `uv run python -m crucible.screen.typescript` from screen/values.py. Do not edit.
import { type Checked, count, flag, list, oneOf, optional, record, text } from "./shape.ts";

export type Pretended = "won" | "lost" | "gave up" | "no result";

const isRewardKind = oneOf("glory", "shard", "crown", "item");

const isMatchState = oneOf("none", "refused", "waiting", "playing", "won", "lost", "void", "owed");

const isKind = oneOf("uu", "ut", "bonus", "team");

const isLevel = oneOf("normal", "improved", "perfect");
export type Level = Checked<typeof isLevel>;

const isMapRow = oneOf("resources", "map", "start");

const isArrow = oneOf("", "up", "down");

const isWins = record({
  count: count,
  of: count,
  words: text,
  tip: text,
  runs: count,
  crucible: flag,
});

const isOwn = record({
  name: text,
  art: text,
  unit: text,
  items: text,
  pieces: text,
  change: flag,
  lock: text,
});

const isLevels = record({
  potential: count,
  potential_max: count,
  potential_tip: text,
  chaos: count,
  chaos_max: count,
  chaos_tip: text,
});

const isMapSign = record({
  art: text,
  words: text,
  arrow: isArrow,
  row: isMapRow,
  medal: count,
});

const isGoal = record({
  name: text,
  text: text,
  line: text,
});

const isModifier = record({
  name: text,
  text: text,
  medal: count,
});
export type Modifier = Checked<typeof isModifier>;

const isSeat = record({
  civ: text,
  art: text,
  ally: flag,
  curses: list(isModifier),
});
export type Seat = Checked<typeof isSeat>;

const isShare = record({
  kind: isRewardKind,
  name: text,
  weight: count,
  tip: text,
});

const isReward = record({
  title: text,
  shares: list(isShare),
  odds: text,
  win: text,
});

const isBoard = record({
  number: count,
  map: text,
  map_art: text,
  signs: list(isMapSign),
  goal: isGoal,
  globals: list(isModifier),
  boons: list(isModifier),
  seats: list(isSeat),
  reward: isReward,
});
export type Board = Checked<typeof isBoard>;

const isEntry = record({
  id: text,
  new: flag,
  waiting: count,
});
export type Entry = Checked<typeof isEntry>;

export const isScreen = record({
  sample: flag,
  notice: text,
  difficulties: list(text),
  difficulty: count,
  wins: optional(isWins),
  own: isOwn,
  levels: isLevels,
  recalculate: flag,
  board: optional(isBoard),
  empty: text,
  can_bring_back: flag,
  menu: list(isEntry),
  fought: count,
});
export type Screen = Checked<typeof isScreen>;

const isPaid = record({
  kind: isRewardKind,
  amount: count,
  name: text,
});

const isFallen = record({
  civ: text,
  art: text,
  paid: isPaid,
});

export const isMatch = record({
  state: isMatchState,
  sample: flag,
  title: text,
  lines: list(text),
  fallen: list(isFallen),
  paid: list(isPaid),
  wins: optional(isWins),
  watch: flag,
});
export type Match = Checked<typeof isMatch>;

const isSaveLine = record({
  id: text,
  name: text,
  civ: text,
  art: text,
  about: text,
  glory: count,
  shards: count,
  crowns: count,
  problem: text,
  parting: text,
});
export type SaveLine = Checked<typeof isSaveLine>;

export const isHome = record({
  sample: flag,
  saves: list(isSaveLine),
  last: text,
  opened: flag,
  added: flag,
  said: text,
});
export type Home = Checked<typeof isHome>;

export const isExport = record({
  text: text,
  said: text,
});
export type Export = Checked<typeof isExport>;

const isTopic = record({
  title: text,
  lines: list(text),
});

const isCivCard = record({
  name: text,
  art: text,
  about: text,
  topics: list(isTopic),
});
export type CivCard = Checked<typeof isCivCard>;

export const isChoice = record({
  civs: list(isCivCard),
  first: text,
});
export type Choice = Checked<typeof isChoice>;

const isOffer = record({
  card: isCivCard,
  region: text,
  owned: flag,
  own: count,
  regional: count,
  toward: count,
  ready: flag,
});
export type Offer = Checked<typeof isOffer>;

export const isShop = record({
  offers: list(isOffer),
  cost: count,
  owned: count,
  first: text,
  said: text,
});
export type Shop = Checked<typeof isShop>;

const isUpgrade = record({
  id: text,
  name: text,
  art: text,
  level: count,
  max: count,
  now: text,
  after: text,
  price: count,
  action: text,
  lock: text,
  mastery: text,
  mastery_text: text,
  every: text,
  spelled: list(text),
});
export type Upgrade = Checked<typeof isUpgrade>;

export const isGlory = record({
  upgrades: list(isUpgrade),
  glory: count,
  said: text,
});
export type Glory = Checked<typeof isGlory>;

const isCrownUpgrade = record({
  id: text,
  tab: text,
  name: text,
  art: text,
  level: count,
  max: count,
  now: text,
  after: text,
  price: count,
  action: text,
  lock: text,
  every: list(text),
  refund: count,
  note: text,
});
export type CrownUpgrade = Checked<typeof isCrownUpgrade>;

export const isCrownShop = record({
  tabs: list(isTopic),
  upgrades: list(isCrownUpgrade),
  crowns: count,
  said: text,
});
export type CrownShop = Checked<typeof isCrownShop>;

const isMark = record({
  name: text,
  art: text,
  down: flag,
});

const isPast = record({
  art: text,
  name: text,
  won: flag,
  about: text,
  marks: list(isMark),
  glory: count,
  shards: count,
  items: text,
});
export type Past = Checked<typeof isPast>;

const isFigure = record({
  name: text,
  value: text,
  note: text,
  art: text,
});
export type Figure = Checked<typeof isFigure>;

const isGroup = record({
  title: text,
  figures: list(isFigure),
});
export type Group = Checked<typeof isGroup>;

export const isHistory = record({
  won: text,
  kept: text,
  battles: list(isPast),
  statistics: list(isGroup),
});
export type History = Checked<typeof isHistory>;

const isFeatCard = record({
  id: text,
  name: text,
  art: text,
  text: text,
  have: count,
  need: count,
  reached: count,
  levels: count,
  sign: isRewardKind,
  pays: count,
  due: flag,
});
export type FeatCard = Checked<typeof isFeatCard>;

const isGoalCard = record({
  id: text,
  name: text,
  art: text,
  tier: count,
  text: text,
  buff: text,
  done: flag,
  due: flag,
});
export type GoalCard = Checked<typeof isGoalCard>;

export const isFeatsPage = record({
  feats: list(isFeatCard),
  civs: list(isFeatCard),
  achievements: list(isGoalCard),
});
export type FeatsPage = Checked<typeof isFeatsPage>;

const isItemTab = record({
  id: text,
  name: text,
});

const isItemCard = record({
  id: text,
  name: text,
  group: text,
  rarity: text,
  word: text,
  type: text,
  main: text,
  costs: text,
  lines: list(text),
  next: text,
  price: count,
  affordable: flag,
  wearable: flag,
  worn: flag,
});
export type ItemCard = Checked<typeof isItemCard>;

export const isItemsPage = record({
  tabs: list(isItemTab),
  cards: list(isItemCard),
  slots: list(text),
});
export type ItemsPage = Checked<typeof isItemsPage>;

const isYourCiv = record({
  name: text,
  art: text,
  owned: flag,
  changed: flag,
  bonuses: list(text),
  units: text,
  techs: text,
  team: text,
});
export type YourCiv = Checked<typeof isYourCiv>;

const isRaise = record({
  level: isLevel,
  text: text,
  shards: count,
  lock: text,
});

const isOwned = record({
  level: isLevel,
  lock: text,
  cost: count,
});

const isPlace = record({
  key: text,
  kind: isKind,
  label: text,
  name: text,
  text: text,
  tag: text,
  tag_name: text,
  civ: text,
  art: text,
  picture: text,
  swapped: flag,
  fixed: flag,
  shut: flag,
  level: isLevel,
  tiers: list(isLevel),
  age: text,
  next: optional(isRaise),
  owned: list(isOwned),
  added: flag,
  double: text,
  double_lock: text,
  cost: count,
});
export type Place = Checked<typeof isPlace>;

const isLostArt = record({
  why: text,
  picked: text,
  choices: list(text),
});

export const isYourCivs = record({
  sample: flag,
  notice: text,
  civ: text,
  art: text,
  civs: list(isYourCiv),
  changes: list(text),
  used: count,
  room: count,
  crowns: count,
  shards: count,
  any_age: flag,
  places: list(isPlace),
  lost_art: isLostArt,
});
export type YourCivs = Checked<typeof isYourCivs>;

const isOption = record({
  key: text,
  civ: text,
  name: text,
  text: text,
  tag: text,
  tag_name: text,
  picture: text,
  own: flag,
  current: flag,
  lock: text,
  cost: count,
});
export type Option = Checked<typeof isOption>;

export const isOptions = record({
  options: list(isOption),
});

const isRunModifier = record({
  name: text,
  text: text,
  everyone: flag,
});

const isRunTheme = record({
  name: text,
  art: text,
  says: text,
  always: list(isRunModifier),
  answers: list(text),
});
export type RunTheme = Checked<typeof isRunTheme>;

const isRunSign = record({
  name: text,
  art: text,
});

const isRunBattle = record({
  numeral: text,
  map: text,
  map_art: text,
  goal: text,
  goal_text: text,
  signs: list(isMapSign),
  enemies: list(isRunSign),
  curses: list(isRunModifier),
  boss: text,
  won: flag,
});
export type RunBattle = Checked<typeof isRunBattle>;

const isRunBoon = record({
  name: text,
  gives: text,
  costs: text,
  wild: flag,
  art: text,
});
export type RunBoon = Checked<typeof isRunBoon>;

const isRunChoice = record({
  id: text,
  text: text,
});

const isRunCrown = record({
  id: text,
  name: text,
  left: count,
  choices: list(isRunChoice),
});

export const isRunPage = record({
  sample: flag,
  said: text,
  theme: optional(isRunTheme),
  battles: list(isRunBattle),
  stage: count,
  civ: text,
  civ_art: text,
  difficulties: list(text),
  difficulty: count,
  fixed: flag,
  held: list(isRunBoon),
  slots: list(text),
  offer: list(isRunBoon),
  offer_title: text,
  offer_note: text,
  offer_number: count,
  note: text,
  action: text,
  prizes: count,
  brings_item: flag,
  crown: list(isRunCrown),
});
export type RunPage = Checked<typeof isRunPage>;
