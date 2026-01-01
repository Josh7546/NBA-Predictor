"use client"

import Image from "next/image"
import { ArrowUpRight } from "lucide-react"

interface PlayerCardProps {
  player: {
    name: string
    team: string
    position: string
    image: string
    stats: {
      points: { current: number; projected: number }
    }
  }
  onClick: () => void
}

export function PlayerCard({ player, onClick }: PlayerCardProps) {
  return (
    <div
      className="group relative overflow-hidden bg-transparent cursor-pointer rounded-xl hover:scale-[1.02] transition-transform"
      onClick={onClick}
    >
      <div className="relative aspect-[3/4] overflow-hidden rounded-xl">
        <Image
          src={player.image || "/placeholder.svg"}
          alt={player.name}
          fill
          className="object-cover transition-transform duration-500 group-hover:scale-105 rounded-xl"
        />

        <div className="absolute inset-0 bg-gradient-to-t from-black via-black/50 to-transparent rounded-xl" />

        <div className="absolute top-4 right-4 flex items-center gap-2 bg-black/70 backdrop-blur-sm px-3 py-1.5 rounded-lg">
          <span className="text-xs font-bold uppercase tracking-wide">{player.position}</span>
          <ArrowUpRight className="w-3.5 h-3.5 opacity-70 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
        </div>
      </div>

      <div className="absolute bottom-0 left-0 right-0 p-6">
        <div className="text-xs font-bold text-[#60a5fa] mb-2 uppercase tracking-widest">{player.team}</div>
        <h3 className="text-2xl font-black tracking-tight mb-4 leading-tight">{player.name}</h3>

        <div className="flex items-center justify-between">
          <div>
            <div className="text-[10px] text-gray-400 mb-1 uppercase tracking-wide font-semibold">Current PPG</div>
            <div className="text-2xl font-bold">{player.stats.points.current}</div>
          </div>
          <div className="text-right">
            <div className="text-[10px] text-gray-400 mb-1 uppercase tracking-wide font-semibold">Proj. PPG</div>
            <div className="text-2xl font-bold text-[#60a5fa] flex items-center gap-1">
              {player.stats.points.projected}
              <ArrowUpRight className="w-4 h-4 text-green-400" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
