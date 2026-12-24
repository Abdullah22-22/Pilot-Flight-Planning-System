// A new random id on every page load, so players never share a game
export const PILOT_ID = Math.floor(Math.random() * 1_000_000_000) + 1;