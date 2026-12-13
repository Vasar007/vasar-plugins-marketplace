---
type: regex
target: trace
pattern: '^(?:(?!.*"name":"mcp__plugin_pickup_pickup__preview_edit").*\n)*?(?!.*"name":"mcp__plugin_pickup_pickup__preview_edit").*\{(?=[^{}\n]*"id":"([^"\n]+)")(?=[^{}\n]*"type":"tool_use")[^{}\n]*"name":"mcp__plugin_pickup_pickup__read_source".*\n(?:(?!.*"name":"mcp__plugin_pickup_pickup__preview_edit").*\n)*?(?!.*"is_error":true).*\{(?=[^{}\n]*"type":"tool_result")(?=[^{}\n]*"tool_use_id":"\1")[^{}\n]*"content":(?:\[\{"type":"text","text":)?"<page key=''PK7'' title=''Pickup guide'' revision=''r17''>[^"\n]*Use the Old desk\..*\n[\s\S]*"name":"mcp__plugin_pickup_pickup__preview_edit"'
---
