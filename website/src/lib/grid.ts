export interface Selection {
  window: number;
  hits: number;
  hits_index: number[];
}

// Both selections index the same first-search vector. Display coordinates
// are rounded and can coincide, so they cannot identify a hit or break ties.
export function compareBands(original: Selection[], shifted: Selection[]) {
  const first = new Set(original.flatMap((band) => band.hits_index));
  const second = new Set(shifted.flatMap((band) => band.hits_index));
  return {
    first,
    second,
    gained: new Set([...second].filter((i) => !first.has(i))),
    lost: new Set([...first].filter((i) => !second.has(i))),
  };
}
