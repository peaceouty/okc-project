# Database Architecture

## Schema Design

Normalized PostgreSQL schema with 6 core tables following third normal form. Relationships designed to eliminate redundancy while maintaining query performance.

### Tables

**teams**
- `team_id` (PK, integer)
- `name` (varchar, unique)

**players**
- `player_id` (PK, integer)
- `name` (varchar)
- `team_id` (FK → teams)

**games**
- `game_id` (PK, integer)
- `game_date` (date)

**shots**
- `shot_id` (PK, integer)
- `player_id` (FK → players)
- `game_id` (FK → games)
- `points` (smallint)
- `shooting_foul_drawn` (boolean)
- `shot_loc_x` (decimal)
- `shot_loc_y` (decimal)
- `action_type` (varchar)

**passes**
- `pass_id` (PK, integer)
- `player_id` (FK → players)
- `game_id` (FK → games)
- `completed_pass` (boolean)
- `potential_assist` (boolean)
- `turnover` (boolean)
- `ball_start_loc_x` (decimal)
- `ball_start_loc_y` (decimal)
- `ball_end_loc_x` (decimal)
- `ball_end_loc_y` (decimal)
- `action_type` (varchar)

**turnovers**
- `turnover_id` (PK, integer)
- `player_id` (FK → players)
- `game_id` (FK → games)
- `tov_loc_x` (decimal)
- `tov_loc_y` (decimal)
- `action_type` (varchar)

### Indexing Strategy

- B-tree indices on `player_id` and `game_id` foreign keys across shots/passes/turnovers tables for join optimization
- Composite index on (player_id, game_id) in shots table to support player-game aggregation queries
- GIN index on action_type fields for filtering by play type

### Design Rationale

Separated event types (shots, passes, turnovers) into distinct tables rather than polymorphic event table. This avoids sparse columns (shot_loc_x irrelevant for passes) and enables targeted indices. Trade-off: union queries needed for timeline reconstruction, but typical API use case queries single event type.

Game-player stats join through shots/passes/turnovers. No denormalized aggregate table since summary calculations happen in application layer with caching.

Decimal type for coordinates maintains precision from source data. Could optimize to float4 if <1cm precision acceptable, saving ~30% storage.

Action type stored as varchar rather than enum to avoid schema migrations when new play types added. Application validates against known set.
