"use client"

import { usePathname } from "next/navigation"
import Link from "next/link"
import { BasketballLogo } from "@/components/basketball-logo"

// Calculate current NBA season dynamically
function getCurrentSeason() {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth() + 1 // 0-indexed
  // NBA season runs Oct-June. If before October, we're in the previous year's season
  const seasonStartYear = month >= 10 ? year : year - 1
  const seasonEndYear = seasonStartYear + 1
  return {
    display: `${seasonStartYear}-${String(seasonEndYear).slice(2)}`,
    endYear: seasonEndYear
  }
}

export function Header() {
  const pathname = usePathname()
  const season = getCurrentSeason()

  return (
    <header className="fixed top-0 left-0 right-0 z-50 bg-[#0a0f1e]/90 backdrop-blur-lg border-b border-[#1e293b]">
      <div className="container mx-auto px-6 h-20 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-3 group">
          <BasketballLogo className="w-11 h-11 transition-transform group-hover:rotate-12" />
          <span className="text-2xl font-black tracking-tight">
            NBA<span className="text-[#6366f1]">VISION</span>
          </span>
        </Link>

        {/* Navigation */}
        <nav className="hidden md:flex items-center gap-8">
          <NavLink href="/" label="Player Projections" active={pathname === "/"} />
          <NavLink href="/matchup" label="Matchup Predictor" active={pathname === "/matchup"} />
          <NavLink href="/standings" label="Season Standings" active={pathname === "/standings"} />
        </nav>

        {/* Actions */}
        <div className="flex items-center gap-4">
          <span className="hidden lg:block text-sm text-muted-foreground">{season.display} Season</span>
          <button className="px-6 py-2.5 text-sm font-bold bg-[#6366f1] hover:bg-[#5558e3] text-white rounded-full transition-colors shadow-lg shadow-[#6366f1]/20">
            Season {season.endYear}
          </button>
        </div>
      </div>
    </header>
  )
}

function NavLink({ href, label, active }: { href: string; label: string; active: boolean }) {
  return (
    <Link
      href={href}
      className={`px-4 py-2.5 text-base font-semibold transition-colors relative group ${active ? "text-white" : "text-gray-400 hover:text-white"
        }`}
    >
      {label}
      {/* Active underline indicator */}
      <span
        className={`absolute -bottom-1 left-0 w-full h-0.5 bg-[#6366f1] transition-transform origin-left ${active ? "scale-x-100" : "scale-x-0 group-hover:scale-x-100"
          }`}
      />
    </Link>
  )
}
