import { TerrainType } from '../types/index.js';
import type { MovementMode } from './MovementMode.js';
import { vehicleTerrainAllows } from '../systems/fieldRulesVehicles.js';

/** Canoe mode (the `canoe` item's ability): River and Lake only, never the sea. The original rolls rivers at the land chance (pass S1, D-S2): x1. */
export class CanoeMode implements MovementMode {
  readonly id = 'canoe';

  canMove(terrain: TerrainType): boolean {
    return vehicleTerrainAllows('canoe', terrain);
  }

  getSpeedMultiplier(_terrain: TerrainType): number {
    return 1.2;
  }

  getEncounterRateMultiplier(): number {
    return 1.0;
  }
}
