# HOI4-style Hyperrealistic Game Architecture

## Core design goals

- Earth-scale strategic simulation with detailed national systems.
- Emphasis on depth: logistics, production, diplomacy, technology, and warfare.
- Modular systems so gameplay features can expand from a minimal engine.
- Data-driven scenario setup with provinces, nations, and events.

## High-level systems

1. World model
   - Region / province definitions
   - Strategic resources and infrastructure
   - Weather / terrain / supply zones (future)

2. Nation model
   - Ideology, stability, war support, tech level
   - Economic model: factories, resources, manpower
   - Diplomacy: relations, alliances, trade, access
   - Production: building, mobilization, doctrine

3. Military model
   - Army groups, armies, divisions, air and naval units
   - Combat resolution across fronts
   - Movement, supply constraints, attrition
   - Fortifications and static defense

4. Event system
   - Random, scripted, and decision-driven events
   - Nation-specific and global events
   - Impact on economy, politics, and military conditions

5. Turn structure
   - Monthly or weekly turns
   - Phase order: diplomacy → production → movement → combat → maintenance → events
   - Save/load state for scenario replay

## Data model

- `Province`
  - id, name, region
  - owner, infrastructure, fortification, resources
  - supply capacity, terrain type

- `Nation`
  - name, ideology, capital, provinces
  - relations, tech, man power, factories
  - stability, war support, policies

- `Army`
  - unit type, strength, organization, location
  - movement points, supply status

- `Event`
  - id, title, description, impact, trigger conditions

## Example game loop

1. Start game with scenario data.
2. Each turn:
   - Update resource production for each nation.
   - Resolve diplomacy and trade.
   - Advance armies and apply movement costs.
   - Resolve combat across contested provinces.
   - Apply attrition, supply, and events.
   - Record summary for UI or AI decision-making.

## Future extensions

- Graphical map and interactive UI
- AI decision-making for nation leaders
- Multiplayer and hotseat support
- Deep doctrine / unit customization
- Realistic economic chain with logistics

## Development notes

- Keep systems decoupled: data model, simulation engine, rule system.
- Use enumerations and config tables for scenario balance.
- Build test cases for province capture, resource flow, and combat.
