import { useEffect, useState } from "react";

/** A number that counts up once when it appears (shown as-is when motion is reduced). */
export function CountUp({ value, prefix = "" }: { value: number; prefix?: string }) {
  const [shown, setShown] = useState(0);
  const still = value === 0 || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  useEffect(() => {
    if (still) {
      return;
    }
    const started = performance.now();
    let frame = 0;
    const tick = (now: number) => {
      const t = Math.min(1, (now - started) / 700);
      setShown(Math.round(value * (1 - (1 - t) ** 3)));
      if (t < 1) {
        frame = requestAnimationFrame(tick);
      }
    };
    frame = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(frame);
    };
  }, [value, still]);
  return (
    <>
      {prefix}
      {(still ? value : shown).toLocaleString()}
    </>
  );
}
