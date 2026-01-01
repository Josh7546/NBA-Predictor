"use client"

import { useState, useEffect } from "react"
import { PlayerCard } from "@/components/player-card"
import { PlayerModal } from "@/components/player-modal"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { usePlayers, useAPIHealth } from "@/hooks/use-players"
import { mapPositionFilter, type PlayerCardData } from "@/lib/types"

const positions = ["All Stars", "Guards", "Forwards", "Centers"] as const
type Position = (typeof positions)[number]

// Loading skeleton for player cards
function PlayerCardSkeleton() {
  return (
    <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-[#1a1f35] to-[#0d1220] border border-white/5">
      <div className="aspect-[3/4] relative">
        <Skeleton className="absolute inset-0 bg-white/5" />
        <div className="absolute top-4 right-4">
          <Skeleton className="h-7 w-20 rounded-full bg-white/10" />
        </div>
        <div className="absolute bottom-0 left-0 right-0 p-6 space-y-3">
          <Skeleton className="h-8 w-3/4 bg-white/10" />
          <Skeleton className="h-4 w-1/2 bg-white/5" />
          <div className="flex gap-4 mt-4">
            <Skeleton className="h-12 w-16 bg-white/5" />
            <Skeleton className="h-12 w-16 bg-white/5" />
            <Skeleton className="h-12 w-16 bg-white/5" />
          </div>
        </div>
      </div>
    </div>
  )
}

export default function HomePage() {
  const [selectedPosition, setSelectedPosition] = useState<Position>("All Stars")
  const [selectedPlayer, setSelectedPlayer] = useState<PlayerCardData | null>(null)

  // Fetch from API
  const { connected, playersLoaded } = useAPIHealth()
  const { players: apiPlayers, loading, error } = usePlayers({
    position: mapPositionFilter(selectedPosition),
    limit: 50,
  })

  // Only show players when API data is loaded
  const displayPlayers = apiPlayers

  const filteredPlayers = displayPlayers.filter((player) => {
    if (selectedPosition === "All Stars") return true
    if (selectedPosition === "Guards") return player.position === "GUARD"
    if (selectedPosition === "Forwards") return player.position === "FORWARD"
    if (selectedPosition === "Centers") return player.position === "CENTER"
    return true
  })

  return (
    <div className="min-h-screen bg-[#0a0f1e] pt-20">
      {/* Hero Section */}
      <section className="container mx-auto px-4 py-20 text-center">
        <h1 className="text-6xl md:text-7xl lg:text-8xl font-black mb-6 tracking-tighter">
          THE FUTURE{" "}
          <span className="bg-gradient-to-r from-[#6366f1] via-[#3b82f6] to-[#06b6d4] bg-clip-text text-transparent">
            IS NOW
          </span>
        </h1>
        <p className="text-lg text-muted-foreground max-w-4xl mx-auto leading-relaxed">
          Advanced AI-driven projections for the 2025-26 Season. Explore player growth trajectories, breakout
          candidates, and statistical forecasts.
        </p>
        {/* API Status Indicator */}
        <div className="mt-4 flex items-center justify-center gap-2 text-sm">
          <span className={`w-2 h-2 rounded-full ${connected ? 'bg-green-500' : 'bg-yellow-500'}`}></span>
          <span className="text-muted-foreground">
            {loading ? 'Loading predictions...' : connected ? 'Live API Data' : 'Demo Mode'}
          </span>
        </div>
      </section>

      {/* Player Projections */}
      <section className="container mx-auto px-4 py-12">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-4">
            <div className="w-1 h-12 bg-[#6366f1] rounded-full" />
            <h2 className="text-4xl md:text-5xl font-black tracking-tight">PLAYER PROJECTIONS</h2>
          </div>

          <div className="flex items-center gap-2">
            {positions.map((position) => (
              <Button
                key={position}
                onClick={() => setSelectedPosition(position)}
                variant="ghost"
                size="sm"
                className={`rounded-full transition-all ${selectedPosition === position
                  ? "bg-white text-black hover:bg-white hover:text-black"
                  : "text-muted-foreground hover:text-foreground"
                  }`}
              >
                {position}
              </Button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            // Show loading skeletons
            <>
              {[1, 2, 3, 4, 5, 6].map((i) => (
                <PlayerCardSkeleton key={i} />
              ))}
            </>
          ) : filteredPlayers.length > 0 ? (
            // Show player cards
            filteredPlayers.map((player) => (
              <PlayerCard key={player.id} player={player} onClick={() => setSelectedPlayer(player)} />
            ))
          ) : (
            // Show empty state
            <div className="col-span-full text-center py-12 text-muted-foreground">
              <p className="text-lg">No players found</p>
              <p className="text-sm mt-2">
                {error ? 'Failed to connect to API. Please ensure the backend is running.' : 'Try selecting a different filter.'}
              </p>
            </div>
          )}
        </div>
      </section>

      {/* Player Modal */}
      {selectedPlayer && (
        <PlayerModal player={selectedPlayer} isOpen={!!selectedPlayer} onClose={() => setSelectedPlayer(null)} />
      )}
    </div>
  )
}
