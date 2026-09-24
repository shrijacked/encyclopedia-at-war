# Week 5 network note

English arena only: 2025 India–Pakistan conflict and 2025 Pahalgam attack.
Window: 22 Apr–30 Jun 2025. Rafale, Indus Waters Treaty, and PL-15 are excluded.
Nodes are Editor_ ids. Usernames containing “bot” are dropped.
A co-edit edge means two editors both edited the same article in that window.
On one article that graph is a clique. That is the definition, not a finding about camps.
A revert edge is an identity revert (the page hash returned to an earlier hash).

- Revert nodes: 500 (`week5_networks.json` → `revert.nodes`)
- Revert edges: 139 (`week5_networks.json` → `revert.edges`)
- Revert components, including isolates: 405 (`week5_networks.json` → `revert.components`)
- Largest revert component: 79 (`week5_networks.json` → `revert.largest_component`)
- Co-edit nodes: 500 (`week5_networks.json` → `coedit.nodes`)
- Co-edit edges: 81495 (`week5_networks.json` → `coedit.edges`)
- Co-edit components: 1 (`week5_networks.json` → `coedit.components`)
- buildup active revert nodes (2025-04-22 to 2025-05-06): 291 (`week5_networks.json` → `phases.buildup.revert.nodes`)
- buildup cumulative revert nodes through 2025-05-06: 291 (`week5_networks.json` → `growth.buildup.revert.nodes`)
- buildup cumulative co-edit nodes through 2025-05-06: 291 (`week5_networks.json` → `growth.buildup.coedit.nodes`)
- war active revert nodes (2025-05-07 to 2025-05-10): 216 (`week5_networks.json` → `phases.war.revert.nodes`)
- war cumulative revert nodes through 2025-05-10: 422 (`week5_networks.json` → `growth.war.revert.nodes`)
- war cumulative co-edit nodes through 2025-05-10: 422 (`week5_networks.json` → `growth.war.coedit.nodes`)
- after_ceasefire active revert nodes (2025-05-11 to 2025-06-30): 152 (`week5_networks.json` → `phases.after_ceasefire.revert.nodes`)
- after_ceasefire cumulative revert nodes through 2025-06-30: 500 (`week5_networks.json` → `growth.after_ceasefire.revert.nodes`)
- after_ceasefire cumulative co-edit nodes through 2025-06-30: 500 (`week5_networks.json` → `growth.after_ceasefire.coedit.nodes`)

Not an RQ1 finding. No camp labels.
