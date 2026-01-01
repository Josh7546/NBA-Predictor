export function BasketballLogo({ className = "w-8 h-8" }: { className?: string }) {
  return (
    <svg viewBox="0 0 100 100" className={className} fill="none" xmlns="http://www.w3.org/2000/svg">
      {/* Main basketball circle */}
      <circle cx="50" cy="50" r="48" fill="#6366f1" stroke="#ffffff" strokeWidth="2" />

      {/* Vertical line */}
      <path d="M 50 2 Q 50 50 50 98" stroke="#ffffff" strokeWidth="2" fill="none" />

      {/* Horizontal curved line */}
      <path d="M 2 50 Q 50 35 98 50" stroke="#ffffff" strokeWidth="2" fill="none" />
      <path d="M 2 50 Q 50 65 98 50" stroke="#ffffff" strokeWidth="2" fill="none" />

      {/* Diagonal curved lines */}
      <path d="M 15 15 Q 50 40 85 85" stroke="#ffffff" strokeWidth="2" fill="none" />
      <path d="M 85 15 Q 50 40 15 85" stroke="#ffffff" strokeWidth="2" fill="none" />
    </svg>
  )
}
