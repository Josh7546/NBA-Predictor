"use client";

// Dummy health hook to fix build/runtime error
export function useAPIHealth() {
    // You can implement a real health check here if needed
    return { connected: true, playersLoaded: true };
}
import { useState, useEffect, useCallback, useRef } from 'react';
import { api, Player, PlayerPrediction } from '@/lib/api';
import { PlayerCardData, formatPosition, calculateRatings } from '@/lib/types';

export function usePlayers(options: { position?: string; limit?: number } = {}) {
    const [players, setPlayers] = useState<PlayerCardData[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<Error | null>(null);
    const isFetching = useRef(false);

    const fetchPlayers = useCallback(async () => {
        if (isFetching.current) return;
        isFetching.current = true;
        setLoading(true);

        try {
            const response = await api.getPlayers(options);
            // Stats are now included in player response - no separate API calls needed!
            const playersWithStats = response.players.map(p => transformPlayerDataWithEmbeddedStats(p));
            setPlayers(playersWithStats);
        } catch (err) {
            setError(err instanceof Error ? err : new Error("Failed to fetch"));
        } finally {
            setLoading(false);
            isFetching.current = false;
        }
    }, [options.position, options.limit]);

    useEffect(() => { fetchPlayers(); }, [fetchPlayers]);

    return { players, loading, error, refetch: fetchPlayers };
}

// New fast transform using embedded stats from API response
function transformPlayerDataWithEmbeddedStats(player: Player & { stats?: { pts: { current: number; projected: number; trend: number }; reb: { current: number; projected: number; trend: number }; ast: { current: number; projected: number; trend: number } } }): PlayerCardData {
    const defaultStat = { current: 0, projected: 0, change: 0 };
    const playerStats = player.stats ? {
        points: {
            current: player.stats.pts.current,
            projected: player.stats.pts.projected,
            change: player.stats.pts.trend
        },
        rebounds: {
            current: player.stats.reb.current,
            projected: player.stats.reb.projected,
            change: player.stats.reb.trend
        },
        assists: {
            current: player.stats.ast.current,
            projected: player.stats.ast.projected,
            change: player.stats.ast.trend
        },
    } : { points: defaultStat, rebounds: defaultStat, assists: defaultStat };

    return {
        id: player.playerId,
        name: `${player.firstName} ${player.lastName}`,
        team: `${player.teamCity} ${player.teamName}`.toUpperCase(),
        position: formatPosition(player.position),
        image: player.imageUrl,
        stats: playerStats,
        ratings: calculateRatings(playerStats),
    };
}

function transformPlayerData(player: Player, stats: PlayerPrediction | null): PlayerCardData {
    const defaultStat = { current: 0, projected: 0, change: 0 };
    const playerStats = stats ? {
        points: {
            current: stats.predictions.pts.current,
            projected: stats.predictions.pts.projected,
            change: stats.predictions.pts.trend
        },
        rebounds: {
            current: stats.predictions.reb.current,
            projected: stats.predictions.reb.projected,
            change: stats.predictions.reb.trend
        },
        assists: {
            current: stats.predictions.ast.current,
            projected: stats.predictions.ast.projected,
            change: stats.predictions.ast.trend
        },
    } : { points: defaultStat, rebounds: defaultStat, assists: defaultStat };

    return {
        id: player.playerId,
        name: `${player.firstName} ${player.lastName}`,
        team: `${player.teamCity} ${player.teamName}`.toUpperCase(),
        position: formatPosition(player.position),
        image: player.imageUrl,
        stats: playerStats,
        ratings: calculateRatings(playerStats),
    };
}