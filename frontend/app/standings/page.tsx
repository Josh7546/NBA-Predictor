"use client"

import { useState, useEffect } from "react"
import { Globe, Sun, Loader2, AlertTriangle } from "lucide-react"

interface TeamStanding {
  rank: number
  team: string
  wins: number
  losses: number
  pct: string
}

interface StandingsData {
  western: TeamStanding[]
  eastern: TeamStanding[]
  season: string
  source?: string
  last_updated?: string
}

export default function StandingsPage() {
  const [standings, setStandings] = useState<StandingsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchStandings = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/standings`)
        if (response.ok) {
          const data = await response.json()
          setStandings(data)
          setError(null)
        } else {
          throw new Error(`API returned ${response.status}`)
        }
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to fetch standings')
        setStandings(null)
      } finally {
        setLoading(false)
      }
    }
    fetchStandings()
  }, [])

  const westernConference = standings?.western || []
  const easternConference = standings?.eastern || []
  const isLiveData = standings?.source === 'NBA.com'

  // Show error state if no data
  if (!loading && !standings) {
    return (
      <div className="min-h-screen bg-[#0a0f1e] pt-20 flex items-center justify-center">
        <div className="text-center">
          <AlertTriangle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-white mb-2">Unable to Load Standings</h2>
          <p className="text-muted-foreground mb-4">{error || 'API connection failed'}</p>
          <p className="text-sm text-muted-foreground">Make sure the API server is running on port 8000</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#0a0f1e] pt-20">
      {/* Hero Section */}
      <section className="container mx-auto px-4 py-16 text-center">
        <h1 className="text-5xl md:text-6xl lg:text-7xl font-black mb-6 tracking-tighter">
          {isLiveData ? 'LIVE ' : 'PROJECTED '}
          <span className="bg-gradient-to-r from-[#6366f1] via-[#3b82f6] to-[#06b6d4] bg-clip-text text-transparent">
            STANDINGS
          </span>
        </h1>
        <p className="text-lg text-muted-foreground max-w-3xl mx-auto leading-relaxed">
          {isLiveData
            ? `Current ${standings?.season || '2024-25'} NBA standings from NBA.com`
            : 'Estimated Win/Loss records based on 10,000 simulations.'
          }
        </p>
        {/* Status indicator */}
        <div className="mt-4 flex items-center justify-center gap-2 text-sm">
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span className="text-muted-foreground">Loading standings...</span>
            </>
          ) : (
            <>
              <span className={`w-2 h-2 rounded-full ${error ? 'bg-yellow-500' : 'bg-green-500'}`}></span>
              <span className="text-muted-foreground">{error || 'Live API Data'}</span>
            </>
          )}
        </div>
      </section>

      {/* Standings */}
      <section className="container mx-auto px-4 py-12 max-w-7xl">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Western Conference */}
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-2xl overflow-hidden">
            <div className="bg-[#1e293b]/50 p-6 border-b border-[#1e293b]">
              <div className="flex items-center gap-3">
                <Globe className="w-6 h-6 text-[#6366f1]" />
                <h2 className="text-xl font-black">WESTERN CONFERENCE</h2>
              </div>
            </div>

            <div className="p-6">
              <div className="grid grid-cols-[24px_1fr_48px_48px_56px] gap-2 text-xs font-bold text-muted-foreground mb-4 px-4 uppercase tracking-wide">
                <div></div>
                <div>TEAM</div>
                <div className="text-right">W</div>
                <div className="text-right">L</div>
                <div className="text-right">PCT</div>
              </div>

              <div className="space-y-2">
                {westernConference.map((team) => (
                  <div
                    key={team.rank}
                    className="grid grid-cols-[24px_1fr_48px_48px_56px] gap-2 items-center bg-[#1e293b]/30 hover:bg-[#1e293b]/50 rounded-lg p-4 transition-colors"
                  >
                    <div className="text-muted-foreground font-bold">{team.rank}</div>
                    <div className="font-bold">{team.team}</div>
                    <div className="text-right font-bold">{team.wins}</div>
                    <div className="text-right text-muted-foreground">{team.losses}</div>
                    <div className="text-right text-muted-foreground">{team.pct}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Eastern Conference */}
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-2xl overflow-hidden">
            <div className="bg-[#1e293b]/50 p-6 border-b border-[#1e293b]">
              <div className="flex items-center gap-3">
                <Sun className="w-6 h-6 text-[#6366f1]" />
                <h2 className="text-xl font-black">EASTERN CONFERENCE</h2>
              </div>
            </div>

            <div className="p-6">
              <div className="grid grid-cols-[24px_1fr_48px_48px_56px] gap-2 text-xs font-bold text-muted-foreground mb-4 px-4 uppercase tracking-wide">
                <div></div>
                <div>TEAM</div>
                <div className="text-right">W</div>
                <div className="text-right">L</div>
                <div className="text-right">PCT</div>
              </div>

              <div className="space-y-2">
                {easternConference.map((team) => (
                  <div
                    key={team.rank}
                    className="grid grid-cols-[24px_1fr_48px_48px_56px] gap-2 items-center bg-[#1e293b]/30 hover:bg-[#1e293b]/50 rounded-lg p-4 transition-colors"
                  >
                    <div className="text-muted-foreground font-bold">{team.rank}</div>
                    <div className="font-bold">{team.team}</div>
                    <div className="text-right font-bold">{team.wins}</div>
                    <div className="text-right text-muted-foreground">{team.losses}</div>
                    <div className="text-right text-muted-foreground">{team.pct}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
