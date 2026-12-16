/** Hand-drawn SVG doodles for the Portify app UI itself. */

export function Squiggle({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 220 14" fill="none" aria-hidden="true" className={className}>
      <path
        d="M3 9 C 25 3, 45 13, 68 8 S 112 3, 135 8 S 180 13, 217 6"
        stroke="currentColor" strokeWidth="4" strokeLinecap="round"
      />
    </svg>
  );
}

export function DoodleArrow({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 90 70" fill="none" aria-hidden="true" className={className}>
      <path
        d="M6 6 C 30 34, 52 48, 78 56 M78 56 L62 52 M78 56 L72 40"
        stroke="currentColor" strokeWidth="3.5" strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function DoodleStar({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 40" fill="none" aria-hidden="true" className={className}>
      <path
        d="M20 3 L23 15 L36 13 L26 21 L31 34 L20 27 L9 34 L14 21 L4 13 L17 15 Z"
        stroke="currentColor" strokeWidth="2.5" strokeLinejoin="round"
      />
    </svg>
  );
}

export function DoodleCircle({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 120 60" fill="none" aria-hidden="true" className={className}>
      <path
        d="M60 6 C 92 4, 114 14, 113 30 C 112 47, 88 55, 58 54 C 28 53, 7 45, 8 29 C 9 14, 34 5, 66 7"
        stroke="currentColor" strokeWidth="3" strokeLinecap="round"
      />
    </svg>
  );
}

export function DoodleSparkles({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 60 40" fill="none" aria-hidden="true" className={className}>
      <path d="M12 6 V22 M4 14 H20 M40 14 V34 M30 24 H50 M54 2 V14 M48 8 H60"
        stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}
