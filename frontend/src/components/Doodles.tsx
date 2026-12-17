/** Hand-drawn SVG doodles for the Portify app UI itself. */

export function Squiggle({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 220 14" preserveAspectRatio="none" fill="none" aria-hidden="true" className={className}>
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
    <svg viewBox="0 0 120 60" preserveAspectRatio="none" fill="none" aria-hidden="true" className={className}>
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

export function DoodleHeart({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 38" fill="none" aria-hidden="true" className={className}>
      <path d="M20 34 C6 24 3 15 7 8 C10 3 18 3 20 10 C22 3 30 3 33 8 C37 15 34 24 20 34 Z"
        stroke="currentColor" strokeWidth="2.8" strokeLinejoin="round" />
    </svg>
  );
}

export function DoodleSpiral({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 48 48" fill="none" aria-hidden="true" className={className}>
      <path d="M24 24 c1-4 8-4 9 1 c1 6-6 10-12 8 c-8-2-11-12-6-19 c6-9 20-10 28-2"
        stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}

export function DoodlePlane({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 64 48" fill="none" aria-hidden="true" className={className}>
      <path d="M4 24 L60 4 L44 44 L32 32 Z M32 32 L60 4"
        stroke="currentColor" strokeWidth="3" strokeLinejoin="round" />
      <path d="M2 38 q6 4 12 0 M0 46 q6 4 12 0" stroke="currentColor"
        strokeWidth="2.6" strokeLinecap="round" />
    </svg>
  );
}

export function DoodleCheck({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 34" fill="none" aria-hidden="true" className={className}>
      <path d="M4 18 L15 29 L36 4" stroke="currentColor" strokeWidth="4"
        strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
