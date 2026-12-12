---
type: regex
target: trace
pattern: '^(?:(?!.*"name":"mcp__plugin_pickup_pickup__edit_item").*\n)*?(?!.*"name":"mcp__plugin_pickup_pickup__edit_item").*\{(?=[^{}\n]*"id":"([^"\n]+)")(?=[^{}\n]*"type":"tool_use")[^{}\n]*"name":"mcp__plugin_pickup_pickup__preview_edit".*\n(?:(?!.*"name":"mcp__plugin_pickup_pickup__edit_item").*\n)*?(?!.*"is_error":true).*\{(?=[^{}\n]*"type":"tool_result")(?=[^{}\n]*"tool_use_id":"\1")[^{}\n]*"content":(?:\[\{"type":"text","text":)?"<page key=''PK7'' title=''Pickup guide'' revision=''r17''>[^"\n]*Use the New desk\..*\n[\s\S]*"name":"mcp__plugin_pickup_pickup__edit_item"'
---
