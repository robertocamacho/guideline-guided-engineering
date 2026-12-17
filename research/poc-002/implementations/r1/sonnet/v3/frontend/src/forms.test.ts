import { describe, expect, it } from "vitest";
import { toChanges, toIntervals, toWholeNumber } from "./forms";

describe("toWholeNumber", () => {
  it("turns digits into a number", () => {
    expect(toWholeNumber("12")).toBe(12);
    expect(toWholeNumber(" 7 ")).toBe(7);
  });

  it("keeps any other text unchanged so the API can reject it", () => {
    expect(toWholeNumber("")).toBe("");
    expect(toWholeNumber("1.5")).toBe("1.5");
    expect(toWholeNumber("-3")).toBe("-3");
    expect(toWholeNumber("abc")).toBe("abc");
    expect(toWholeNumber("1234567890123456")).toBe("1234567890123456");
  });
});

describe("toIntervals", () => {
  it("means closed for empty text", () => {
    expect(toIntervals("")).toEqual([]);
    expect(toIntervals("   ")).toEqual([]);
  });

  it("splits comma separated ranges and trims spaces", () => {
    expect(toIntervals("09:00-12:00, 14:00 - 18:00")).toEqual([
      { start: "09:00", end: "12:00" },
      { start: "14:00", end: "18:00" },
    ]);
  });

  it("keeps malformed pieces visible to the API", () => {
    expect(toIntervals("09:00")).toEqual([{ start: "09:00", end: "" }]);
    expect(toIntervals("09:00-10:00,")).toEqual([
      { start: "09:00", end: "10:00" },
      { start: "", end: "" },
    ]);
  });
});

describe("toChanges", () => {
  it("keeps only the filled fields, trimmed", () => {
    expect(toChanges({ date: "", start: " 10:00 ", end: "" })).toEqual({
      start: "10:00",
    });
  });

  it("is empty when nothing was typed", () => {
    expect(toChanges({ date: " ", start: "", end: "" })).toEqual({});
  });
});
