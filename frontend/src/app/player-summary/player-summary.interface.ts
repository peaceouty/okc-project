// Player summary API response interface
export interface PlayerSummary {
  name: string;
  playerID: number;
  totalShotAttempts: number;
  totalPoints: number;
  totalPasses: number;
  totalPotentialAssists: number;
  totalTurnovers: number;
  totalPassingTurnovers: number;
  pickAndRollCount: number;
  isolationCount: number;
  postUpCount: number;
  offBallScreenCount: number;
  pickAndRoll: ActionStats;
  isolation: ActionStats;
  postUp: ActionStats;
  offBallScreen: ActionStats;
}

export interface ActionStats {
  totalShotAttempts: number;
  totalPoints: number;
  totalPasses: number;
  totalPotentialAssists: number;
  totalTurnovers: number;
  totalPassingTurnovers: number;
  shots: ShotEvent[];
  passes: PassEvent[];
  turnovers: TurnoverEvent[];
}

export interface ShotEvent {
  loc: [number, number]; // [x, y] coordinates in feet
  points: number;
}

export interface PassEvent {
  startLoc: [number, number];
  endLoc: [number, number];
  isCompleted: boolean;
  isPotentialAssist: boolean;
  isTurnover: boolean;
}

export interface TurnoverEvent {
  loc: [number, number];
}
