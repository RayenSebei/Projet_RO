// Parameters in Neo4j Browser:
// :param ship => 'AURORA';
// :param underKeelMargin => 1.0;

// 1. Filter the compatible ports using synthetic physical assumptions.
MATCH (s:Ship:Nereis {id: $ship}), (p:Port:Nereis)
WHERE p.depth >= s.draft + $underKeelMargin AND p.max_length >= s.length
RETURN p.id, p.name, p.depth, p.max_length;

// 2. Read corridors and weather zone observations (base scenario values).
MATCH (r:Route:Nereis)-[:HAS_LEG]->(l:Leg)
MATCH (l)-[:DEPARTS_FROM]->(a:Port), (l)-[:ARRIVES_AT]->(b:Port)
MATCH (l)-[:CROSSES]->(w:WeatherZone)
RETURN l.id, a.name, b.name, l.distance, w.id, w.wave, w.wind;

// 3. Retrieve contextual rules and their sources.
MATCH (s:Ship:Nereis {id:$ship})<-[:APPLIES_TO]-(reg:Regulation)
MATCH (l:Leg:Nereis)-[:SUBJECT_TO]->(reg)
RETURN reg.name, reg.limit_sulfur, reg.effective, reg.source, collect(l.id);

// 4. Explore the knowledge graph.
MATCH (a:Nereis)-[r]->(b:Nereis) RETURN a,r,b;

// 5. Dataset completeness: 30 business nodes; metadata is separate.
MATCH (n:Nereis) RETURN labels(n) AS labels, count(*) AS count;
