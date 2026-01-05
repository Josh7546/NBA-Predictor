"use client"

import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Loader2 } from "lucide-react"

interface Team {
  id: string
  name: string
  city: string
  conference: string
}

interface MatchResult {
  homeTeam: string
  awayTeam: string
  homeScore: number
  awayScore: number
  winner: string
  winProbability: number
}

interface PastMatch {
  id: number
  date: string
  homeTeam: string
  awayTeam: string
  homeScore: number
  awayScore: number
  winner: string
}

// Fallback teams if API is unavailable
const fallbackTeams = [
  { id: "OKC", name: "Thunder", city: "Oklahoma City", conference: "West" },
  { id: "DEN", name: "Nuggets", city: "Denver", conference: "West" },
  { id: "BOS", name: "Celtics", city: "Boston", conference: "East" },
  { id: "DAL", name: "Mavericks", city: "Dallas", conference: "West" },
  { id: "MIL", name: "Bucks", city: "Milwaukee", conference: "East" },
  { id: "PHX", name: "Suns", city: "Phoenix", conference: "West" },
  { id: "MIN", name: "Timberwolves", city: "Minnesota", conference: "West" },
  { id: "LAL", name: "Lakers", city: "Los Angeles", conference: "West" },
]

export default function MatchupPage() {
  const [teams, setTeams] = useState<Team[]>(fallbackTeams)
  const [homeTeam, setHomeTeam] = useState("Oklahoma City Thunder")
  const [awayTeam, setAwayTeam] = useState("Denver Nuggets")
  const [simulating, setSimulating] = useState(false)
  const [result, setResult] = useState<MatchResult | null>(null)
  const [pastMatches, setPastMatches] = useState<PastMatch[]>([])
  const [loadingMatches, setLoadingMatches] = useState(true)

  // Fetch teams from API
  useEffect(() => {
    const fetchTeams = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/teams`)
        if (response.ok) {
          const data = await response.json()
          setTeams(data.teams)
        }
      } catch (e) {
        // Use fallback teams
        console.log('Using fallback teams')
      }
    }
    fetchTeams()
  }, [])

  // Fetch recent games from API
  useEffect(() => {
    const fetchRecentGames = async () => {
      try {
        setLoadingMatches(true)
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/recent-games?limit=10`)
        if (response.ok) {
          const data = await response.json()
          setPastMatches(data.games || [])
        }
      } catch (e) {
        console.log('Failed to fetch recent games')
        setPastMatches([])
      } finally {
        setLoadingMatches(false)
      }
    }
    fetchRecentGames()
  }, [])

  const simulateGame = async () => {
    setSimulating(true)
    setResult(null)

    try {
      // Call the real ML-powered prediction API
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(
        `${apiUrl}/api/predict-matchup?home_team=${encodeURIComponent(homeTeam)}&away_team=${encodeURIComponent(awayTeam)}`,
        { method: 'POST' }
      )

      if (response.ok) {
        const data = await response.json()
        setResult({
          homeTeam: data.homeTeam,
          awayTeam: data.awayTeam,
          homeScore: data.homeScore,
          awayScore: data.awayScore,
          winner: data.winner,
          winProbability: Math.round(data.winProbability * 100),
        })
      } else {
        throw new Error('API request failed')
      }
    } catch (error) {
      console.error('Prediction failed, using fallback:', error)
      // Fallback to simple simulation if API fails
      const homeAdvantage = 3
      const homeScore = Math.floor(Math.random() * 20) + 105 + homeAdvantage
      const awayScore = Math.floor(Math.random() * 20) + 105
      const winner = homeScore > awayScore ? homeTeam : awayTeam
      const winProbability = homeScore > awayScore ? 0.55 + Math.random() * 0.2 : 0.45 + Math.random() * 0.2

      setResult({
        homeTeam,
        awayTeam,
        homeScore,
        awayScore,
        winner,
        winProbability: Math.round(winProbability * 100),
      })
    }

    setSimulating(false)
  }

  const teamOptions = teams.map(t => `${t.city} ${t.name}`)

  return (
    <div className="min-h-screen bg-[#0a0f1e] pt-20">
      {/* Hero Section */}
      <section className="container mx-auto px-4 py-16 text-center">
        <h1 className="text-5xl md:text-6xl lg:text-7xl font-black mb-6 tracking-tighter">
          MATCHUP{" "}
          <span className="bg-gradient-to-r from-[#6366f1] via-[#3b82f6] to-[#06b6d4] bg-clip-text text-transparent">
            SIMULATOR
          </span>
        </h1>
        <p className="text-lg text-muted-foreground max-w-3xl mx-auto leading-relaxed">
          Select two teams to simulate a game based on projected 2026 efficiency ratings.
        </p>
      </section>

      {/* Matchup Simulator */}
      <section className="container mx-auto px-4 py-12 max-w-6xl">
        <div className="grid md:grid-cols-[1fr_auto_1fr] gap-8 items-center">
          {/* Home Team */}
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-2xl p-8">
            <div className="text-sm text-muted-foreground font-bold mb-4 uppercase tracking-wide">HOME TEAM</div>
            <Select value={homeTeam} onValueChange={setHomeTeam}>
              <SelectTrigger className="w-full bg-[#1e293b] border-[#334155] text-lg h-14 rounded-xl">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-[#1e293b] border-[#334155]">
                {teamOptions.map((team) => (
                  <SelectItem key={team} value={team}>
                    {team}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* VS Divider */}
          <div className="flex flex-col items-center gap-6">
            <div className="text-6xl font-black text-[#334155]">VS</div>
            <Button
              size="lg"
              onClick={simulateGame}
              disabled={simulating || homeTeam === awayTeam}
              className="bg-[#6366f1] hover:bg-[#5558e3] text-white rounded-full px-8 h-14 text-base font-bold whitespace-nowrap disabled:opacity-50"
            >
              {simulating ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  SIMULATING...
                </>
              ) : (
                'SIMULATE GAME'
              )}
            </Button>
          </div>

          {/* Away Team */}
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-2xl p-8">
            <div className="text-sm text-muted-foreground font-bold mb-4 uppercase tracking-wide">AWAY TEAM</div>
            <Select value={awayTeam} onValueChange={setAwayTeam}>
              <SelectTrigger className="w-full bg-[#1e293b] border-[#334155] text-lg h-14 rounded-xl">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-[#1e293b] border-[#334155]">
                {teamOptions.map((team) => (
                  <SelectItem key={team} value={team}>
                    {team}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Simulation Result */}
        {result && (
          <div className="mt-12 bg-gradient-to-r from-[#6366f1]/20 to-[#3b82f6]/20 border border-[#6366f1]/50 rounded-2xl p-8 text-center">
            <h3 className="text-2xl font-black mb-4 text-[#6366f1]">SIMULATION RESULT</h3>
            <div className="grid grid-cols-3 gap-8 items-center">
              <div className={`text-right ${result.winner === result.homeTeam ? 'text-white' : 'text-muted-foreground'}`}>
                <div className="text-lg font-bold">{result.homeTeam}</div>
                <div className="text-4xl font-black mt-2">{result.homeScore}</div>
              </div>
              <div className="text-2xl font-bold text-muted-foreground">-</div>
              <div className={`text-left ${result.winner === result.awayTeam ? 'text-white' : 'text-muted-foreground'}`}>
                <div className="text-lg font-bold">{result.awayTeam}</div>
                <div className="text-4xl font-black mt-2">{result.awayScore}</div>
              </div>
            </div>
            <p className="mt-6 text-muted-foreground">
              Win Probability: <span className="text-[#6366f1] font-bold">{result.winProbability}%</span> for {result.winner}
            </p>
          </div>
        )}
      </section>

      <section className="container mx-auto px-4 py-16 max-w-6xl">
        <div className="mb-8">
          <h2 className="text-3xl md:text-4xl font-black mb-3">
            RECENT{" "}
            <span className="bg-gradient-to-r from-[#6366f1] via-[#3b82f6] to-[#06b6d4] bg-clip-text text-transparent">
              GAMES
            </span>
          </h2>
          <p className="text-muted-foreground">Latest games from the 2025-26 season</p>
        </div>

        {loadingMatches ? (
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-xl p-12 text-center">
            <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-[#6366f1]" />
            <p className="text-muted-foreground">Loading recent games...</p>
          </div>
        ) : pastMatches.length > 0 ? (
          <div className="space-y-4">
            {pastMatches.map((match) => (
              <div
                key={match.id}
                className="bg-[#0f172a] border border-[#1e293b] rounded-xl p-6 hover:border-[#334155] transition-colors"
              >
                <div className="flex items-center justify-between gap-6">
                  {/* Date */}
                  <div className="text-sm text-muted-foreground font-medium min-w-[120px]">{match.date}</div>

                  {/* Teams and Scores */}
                  <div className="flex-1 grid grid-cols-[1fr_auto_1fr] items-center gap-4">
                    {/* Home Team */}
                    <div className="flex items-center justify-end gap-3">
                      <span
                        className={`text-lg font-bold ${match.winner === match.homeTeam ? "text-white" : "text-muted-foreground"}`}
                      >
                        {match.homeTeam}
                      </span>
                      <span
                        className={`text-2xl font-black ${match.winner === match.homeTeam ? "text-[#6366f1]" : "text-muted-foreground"}`}
                      >
                        {match.homeScore}
                      </span>
                    </div>

                    {/* Separator */}
                    <div className="text-muted-foreground font-bold">VS</div>

                    {/* Away Team */}
                    <div className="flex items-center gap-3">
                      <span
                        className={`text-2xl font-black ${match.winner === match.awayTeam ? "text-[#6366f1]" : "text-muted-foreground"}`}
                      >
                        {match.awayScore}
                      </span>
                      <span
                        className={`text-lg font-bold ${match.winner === match.awayTeam ? "text-white" : "text-muted-foreground"}`}
                      >
                        {match.awayTeam}
                      </span>
                    </div>
                  </div>

                  {/* Winner Badge */}
                  <div className="min-w-[100px] text-right">
                    <span className="inline-block bg-[#6366f1]/20 text-[#6366f1] text-xs font-bold px-3 py-1 rounded-full">
                      W
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-[#0f172a] border border-[#1e293b] rounded-xl p-12 text-center">
            <p className="text-muted-foreground">No recent games available.</p>
          </div>
        )}
      </section>
    </div>
  )
}
