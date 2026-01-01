/**
 * Shared TypeScript types for NBA Vision frontend
 */

// Player card display format (UI-focused)
export interface PlayerCardData {
    id: number;
    name: string;
    team: string;
    position: string;
    image: string;
    stats: {
        points: { current: number; projected: number; change: number };
        rebounds: { current: number; projected: number; change: number };
        assists: { current: number; projected: number; change: number };
    };
    ratings: {
        scoringImpact: number;
        playmaking: number;
        defenseRebounding: number;
    };
}

// Team data for matchup predictor
export interface Team {
    id: string;
    name: string;
    city: string;
    abbreviation: string;
    logo?: string;
    offRtg?: number;
    defRtg?: number;
}

// Match history
export interface Match {
    id: number;
    date: string;
    homeTeam: string;
    awayTeam: string;
    homeScore: number;
    awayScore: number;
    winner: string;
}

// Conference standings
export interface TeamStanding {
    rank: number;
    team: string;
    wins: number;
    losses: number;
    pct: string;
}

// Position filter options
export type PositionFilter = 'All Stars' | 'Guards' | 'Forwards' | 'Centers';

// Map position filter to API position code
export function mapPositionFilter(filter: PositionFilter): string | undefined {
    switch (filter) {
        case 'Guards': return 'G';
        case 'Forwards': return 'F';
        case 'Centers': return 'C';
        default: return undefined;
    }
}

// Map API position to display format
export function formatPosition(position: string): string {
    if (!position) return 'FORWARD';

    const pos = position.toUpperCase();
    if (pos.includes('G')) return 'GUARD';
    if (pos.includes('C') && !pos.includes('F')) return 'CENTER';
    return 'FORWARD';
}

// Generate player image URL (NBA CDN or fallback)
export function getPlayerImageUrl(playerId: number): string {
    // Try NBA CDN first, fallback handled in component
    return `https://cdn.nba.com/headshots/nba/latest/1040x760/${playerId}.png`;
}

// Calculate rating from stats (0-100)
export function calculateRatings(stats: PlayerCardData['stats']): PlayerCardData['ratings'] {
    // Use safe fallback values and avoid division by zero
    const safe = (num: number, denom: number) => denom > 0 ? num / denom : 0;
    const scoringImpact = Math.min(100, Math.round(safe(stats.points.projected, 35) * 100));
    const playmaking = Math.min(100, Math.round(safe(stats.assists.projected, 12) * 100));
    const defenseRebounding = Math.min(100, Math.round(safe(stats.rebounds.projected, 15) * 100));
    return { scoringImpact, playmaking, defenseRebounding };
}
