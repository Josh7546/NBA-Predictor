/**
 * NBA Vision API Client
 */
const API_BASE_URL = 'http://127.0.0.1:8000';

export interface Player {
    playerId: number;
    firstName: string;
    lastName: string;
    position: string;
    teamCity: string;
    teamName: string;
    imageUrl: string;
    height?: string;
    weight?: number;
}

export interface PlayerStats {
    current: number;
    projected: number;
    trend: number;
}

export interface PlayerPrediction {
    playerId: number;
    predictions: {
        pts: PlayerStats;
        reb: PlayerStats;
        ast: PlayerStats;
    };
}

export interface PlayersResponse {
    total: number;
    players: Player[];
}

class NBAVisionAPI {
    private baseUrl: string = API_BASE_URL;

    private async fetch<T>(endpoint: string): Promise<T> {
        const url = `${this.baseUrl}${endpoint}`;
        const response = await fetch(url, {
            headers: { 'Content-Type': 'application/json' },
        });
        if (!response.ok) throw new Error(`API Error: ${response.status}`);
        return response.json();
    }

    async getHealth() { return this.fetch('/api/health'); }

    async getPlayers(options?: { position?: string; limit?: number }): Promise<PlayersResponse> {
        let path = '/api/players';
        const params = new URLSearchParams();
        if (options?.position) params.append('position', options.position);
        if (options?.limit) params.append('limit', options.limit.toString());
        if (params.toString()) path += `?${params.toString()}`;
        return this.fetch<PlayersResponse>(path);
    }

    async getPlayerStats(playerId: number): Promise<PlayerPrediction> {
        return this.fetch<PlayerPrediction>(`/api/stats/${playerId}`);
    }
}

export const api = new NBAVisionAPI();