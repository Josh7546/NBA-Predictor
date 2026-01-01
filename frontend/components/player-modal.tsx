"use client"

import { useState } from "react"
import { X, ArrowUpRight, ArrowDownRight, BarChart3, Sparkles, TrendingUp, Clock } from "lucide-react"
import Image from "next/image"
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog"
import { VisuallyHidden } from "@radix-ui/react-visually-hidden"
import { calculateRatings } from "@/lib/types"

interface PlayerModalProps {
  player: {
    name: string
    team: string
    position: string
    image: string
    stats: {
      points: { current: number; projected: number; change: number }
      rebounds: { current: number; projected: number; change: number }
      assists: { current: number; projected: number; change: number }
    }
    ratings: {
      scoringImpact: number
      playmaking: number
      defenseRebounding: number
    }
  }
  isOpen: boolean
  onClose: () => void
}

export function PlayerModal({ player, isOpen, onClose }: PlayerModalProps) {
  const [showProjected, setShowProjected] = useState(true)

  // Dynamically calculate ratings based on toggle

  // Always provide valid numbers and avoid division by zero
  const statsForRatings = {
    points: showProjected
      ? {
        current: Number(player.stats.points.current) || 0,
        projected: Number(player.stats.points.projected) || 0,
        change: Number(player.stats.points.change) || 0,
      }
      : {
        current: Number(player.stats.points.current) || 0,
        projected: Number(player.stats.points.current) || 0, // Use current for both
        change: 0,
      },
    rebounds: showProjected
      ? {
        current: Number(player.stats.rebounds.current) || 0,
        projected: Number(player.stats.rebounds.projected) || 0,
        change: Number(player.stats.rebounds.change) || 0,
      }
      : {
        current: Number(player.stats.rebounds.current) || 0,
        projected: Number(player.stats.rebounds.current) || 0,
        change: 0,
      },
    assists: showProjected
      ? {
        current: Number(player.stats.assists.current) || 0,
        projected: Number(player.stats.assists.projected) || 0,
        change: Number(player.stats.assists.change) || 0,
      }
      : {
        current: Number(player.stats.assists.current) || 0,
        projected: Number(player.stats.assists.current) || 0,
        change: 0,
      },
  };
  const dynamicRatings = calculateRatings(statsForRatings);

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      {/* 1. FORCED DASHBOARD SCALE: Using !max-w-none to ignore default constraints */}
      <DialogContent className="w-[95vw] max-w-[1300px] !max-w-none h-fit min-h-[80vh] p-0 gap-0 bg-[#0B1224] border-[#1e293b] overflow-hidden rounded-3xl shadow-2xl">

        {/* Accessible title for screen readers */}
        <VisuallyHidden>
          <DialogTitle>{player.name} - Player Stats</DialogTitle>
        </VisuallyHidden>

        {/* Scrollbar Styling: Custom CSS to make the scrollbar fit the dark aesthetic */}
        <style jsx global>{`
          .custom-scrollbar::-webkit-scrollbar {
            width: 8px;
          }
          .custom-scrollbar::-webkit-scrollbar-track {
            background: #0B1224;
          }
          .custom-scrollbar::-webkit-scrollbar-thumb {
            background: #1e293b;
            border-radius: 10px;
          }
          .custom-scrollbar::-webkit-scrollbar-thumb:hover {
            background: #2d3749;
          }
        `}</style>

        <div className="flex flex-col md:flex-row w-full h-full relative overflow-hidden">

          {/* LEFT PANEL: Player Visuals */}
          <div className="relative w-full md:w-[40%] h-[400px] md:h-auto overflow-hidden border-r border-[#1e293b]">
            <Image
              src={player.image || "/placeholder.svg"}
              alt={player.name}
              fill
              className="object-cover"
              priority
              quality={100}
              unoptimized
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/95 via-black/40 to-transparent" />

            <div className="absolute bottom-0 left-0 right-0 p-10">
              <div className="flex items-center gap-3 mb-4">
                <div className="bg-[#6366f1] text-white text-xs font-black px-4 py-2 rounded-md uppercase tracking-wider shadow-lg">
                  {player.team}
                </div>
                <div className="bg-white/10 backdrop-blur-md text-white text-xs font-black px-4 py-2 rounded-md uppercase tracking-wider border border-white/10">
                  {player.position}
                </div>
              </div>
              <h2 className="text-5xl lg:text-6xl font-black text-white tracking-tighter mb-2 leading-[0.85] drop-shadow-2xl">
                {player.name}
              </h2>
              <p className="text-[10px] text-gray-500 uppercase tracking-widest font-bold opacity-60">NBA Vision Official Data</p>
            </div>
          </div>

          {/* RIGHT PANEL: Data & Stats with Custom Dark Scrollbar */}
          <div className="relative w-full md:w-[60%] bg-[#0B1224] p-8 md:p-16 overflow-y-auto max-h-[90vh] custom-scrollbar">

            {/* Header with Toggle */}
            <div className="flex items-center justify-between mb-10">
              <div className="flex items-center gap-4">
                <div className={`w-12 h-12 rounded-xl flex items-center justify-center shadow-xl ${showProjected
                  ? 'bg-[#6366f1] shadow-[#6366f1]/20'
                  : 'bg-emerald-500 shadow-emerald-500/20'
                  }`}>
                  {showProjected ? (
                    <TrendingUp className="w-6 h-6 text-white" />
                  ) : (
                    <Clock className="w-6 h-6 text-white" />
                  )}
                </div>
                <h3 className="text-2xl md:text-3xl font-bold text-white tracking-tight">
                  {showProjected ? 'Season 2025-26 Projection' : 'Current Season Stats'}
                </h3>
              </div>
            </div>

            {/* Toggle Switch */}
            <div className="flex items-center justify-center mb-10">
              <div className="inline-flex items-center bg-white/5 rounded-full p-1.5 border border-white/10">
                <button
                  onClick={() => setShowProjected(false)}
                  className={`flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-bold transition-all ${!showProjected
                    ? 'bg-emerald-500 text-white shadow-lg shadow-emerald-500/30'
                    : 'text-gray-400 hover:text-white'
                    }`}
                >
                  <Clock className="w-4 h-4" />
                  Current
                </button>
                <button
                  onClick={() => setShowProjected(true)}
                  className={`flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-bold transition-all ${showProjected
                    ? 'bg-[#6366f1] text-white shadow-lg shadow-[#6366f1]/30'
                    : 'text-gray-400 hover:text-white'
                    }`}
                >
                  <TrendingUp className="w-4 h-4" />
                  Projected
                </button>
              </div>
            </div>

            {/* STAT CARDS: Spread out horizontally */}
            <div className="flex flex-row justify-between gap-6 mb-16">
              <StatCard
                label="POINTS"
                current={player.stats.points.current}
                projected={player.stats.points.projected}
                change={player.stats.points.change}
                showProjected={showProjected}
              />
              <StatCard
                label="REBOUNDS"
                current={player.stats.rebounds.current}
                projected={player.stats.rebounds.projected}
                change={player.stats.rebounds.change}
                showProjected={showProjected}
              />
              <StatCard
                label="ASSISTS"
                current={player.stats.assists.current}
                projected={player.stats.assists.projected}
                change={player.stats.assists.change}
                showProjected={showProjected}
              />
            </div>

            {/* PROGRESS BARS: Impact Scores */}
            <div className="space-y-10 mb-12">
              <RatingBar
                label="Scoring Impact"
                value={dynamicRatings.scoringImpact}
                gradient="from-[#4f80ff] to-[#06b6d4]"
              />
              <RatingBar label="Playmaking" value={dynamicRatings.playmaking} gradient="from-[#8b5cf6] to-[#ec4899]" />
              <RatingBar
                label="Defense & Rebounding"
                value={dynamicRatings.defenseRebounding}
                gradient="from-[#f97316] to-[#fbbf24]"
              />
            </div>

            {/* AI ANALYSIS SECTION */}
            <div className="bg-white/5 rounded-2xl p-8 border border-white/10 backdrop-blur-sm">
              <div className="flex items-center gap-3 mb-4">
                <Sparkles className="w-5 h-5 text-[#6366f1]" />
                <span className="text-xs font-black text-[#6366f1] uppercase tracking-[0.2em]">AI Scout Analysis</span>
              </div>
              <p className="text-base text-gray-400 leading-relaxed font-medium">
                {showProjected ? (
                  <>
                    Based on historical trends and age trajectory, {player.name.split(" ")[0]} is projected to
                    {player.stats.points.change > 0 ? ' improve' : ' maintain'} performance.
                    The model analyzes career patterns, physical attributes, and position-specific aging curves
                    to generate these projections.
                  </>
                ) : (
                  <>
                    {player.name.split(" ")[0]}&apos;s current season statistics reflect their role as a key contributor
                    for the {player.team}. These numbers represent per-game averages from the ongoing season.
                  </>
                )}
              </p>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}

function StatCard({
  label,
  current,
  projected,
  change,
  showProjected,
}: {
  label: string
  current: number
  projected: number
  change: number
  showProjected: boolean
}) {
  const isPositive = change > 0
  const displayValue = showProjected ? projected : current

  return (
    <div className="flex-1 bg-white/5 rounded-2xl p-6 border border-white/5 hover:border-white/10 transition-colors min-w-0">
      <div className="text-[10px] text-gray-500 font-black mb-4 uppercase tracking-[0.15em]">{label}</div>
      <div className="flex items-baseline justify-start gap-2 mb-2">
        <span className="text-4xl lg:text-5xl font-black text-white tracking-tighter leading-none">
          {displayValue.toFixed(1)}
        </span>
        <span className="text-xs text-gray-500 font-bold">PG</span>
      </div>
      {showProjected ? (
        <div className={`flex items-center gap-2 text-sm font-black ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
          {isPositive ? (
            <ArrowUpRight className="w-4 h-4" />
          ) : (
            <ArrowDownRight className="w-4 h-4" />
          )}
          {isPositive ? "+" : ""}{change.toFixed(1)}%
        </div>
      ) : (
        <div className="flex items-center gap-2 text-sm font-medium text-gray-500">
          <span>2024-25 Season</span>
        </div>
      )}
    </div>
  )
}

function RatingBar({ label, value, gradient }: { label: string; value: number; gradient: string }) {
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <span className="text-sm font-black text-gray-500 uppercase tracking-widest">{label}</span>
        <span className="text-2xl font-black text-white tracking-tight">{value}/100</span>
      </div>
      <div className="h-2.5 bg-white/5 rounded-full overflow-hidden">
        <div
          className={`h-full bg-gradient-to-r ${gradient} rounded-full transition-all duration-1000 ease-out shadow-[0_0_15px_rgba(99,102,241,0.3)]`}
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  )
}
