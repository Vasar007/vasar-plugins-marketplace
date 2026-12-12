---
type: regex
target: mock_calls
pattern: '"tool":"(?:[\w-]*__)?read_revision","input":\{(?=[^}\n]*"page":"PK7")(?=[^}\n]*"revision":"r18")[^}\n]*\},"output":"<page key=''PK7'' title=''Pickup guide'' revision=''r18''><section id=''pickup''><list><item id=''desk''>Use the New desk\.<image id=''map-A''(?:/>|></image>)</item></list><macro id=''hours'' mode=''local''(?:/>|></macro>)</section><section id=''returns''><image id=''bin-B''(?:/>|></image>)<table id=''hours-table''><row><cell>Friday</cell><cell>16:00</cell></row></table></section></page>(?:(?:\\r)?\\n)?","verdict":"ok"'
---
