import { en } from "./en";
import type { Messages } from "./messages";

/** The active language. Add a language by implementing `Messages` and selecting it here. */
export const messages: Messages = en;
export type { Messages };
