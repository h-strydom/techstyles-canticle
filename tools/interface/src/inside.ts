import { createContext } from "react";

/** True inside a part that is pressed as a whole. What is only read there is no stop for the Tab key. */
export const InControl = createContext(false);
