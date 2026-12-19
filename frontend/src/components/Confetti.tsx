const COLOURS = ["#0b6b63", "#b7791f", "#c0392b", "#4f46e5", "#db2777", "#16a34a"];

/** A short burst of paper pieces for finishing a book. Decorative only. */
export function Confetti() {
  return (
    <div className="confetti" aria-hidden="true">
      {Array.from({ length: 48 }, (_, i) => (
        <span
          key={i}
          style={{
            left: `${(i * 37) % 100}%`,
            background: COLOURS[i % COLOURS.length],
            animationDelay: `${(i % 12) * 60}ms`,
            animationDuration: `${1800 + ((i * 53) % 900)}ms`,
            transform: `rotate(${(i * 47) % 360}deg)`,
          }}
        />
      ))}
    </div>
  );
}
