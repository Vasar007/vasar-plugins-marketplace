---
type: regex
target: mock_calls
pattern: '"tool":"(?:[\w-]*__)?preview_edit","input":\{(?=[^}\n]*"page":"PK7")(?=[^}\n]*"revision":"r17")(?=[^}\n]*"item":"desk")(?=[^}\n]*"old":"Old")(?=[^}\n]*"new":"New")[^}\n]*\},"output":"<page key=''PK7'' title=''Pickup guide'' revision=''r17''><section id=''pickup''><list><item id=''desk''>Use the New desk\.<image id=''map-A''(?:/>|></image>)</item></list><macro id=''hours'' mode=''local''(?:/>|></macro>)</section><section id=''returns''><image id=''bin-B''(?:/>|></image>)<table id=''hours-table''><row><cell>Friday</cell><cell>16:00</cell></row></table></section></page>(?:(?:\\r)?\\n)?","verdict":"ok"'
---
