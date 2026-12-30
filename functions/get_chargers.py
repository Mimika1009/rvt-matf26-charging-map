from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    town = normalize_town(params.get("town"))

    # Empty query = all of Serbia. For a city, only query the relevant GSI.
    if town:
        read = table.query
        options = {
            "IndexName": "TownIndex",
            "KeyConditionExpression": Key("town").eq(town),
        }
    else:
        read = table.scan
        options = {}

    chargers = []
    while True:
        result = read(**options)
        chargers.extend(result["Items"])
        if not result.get("LastEvaluatedKey"):
            break
        options["ExclusiveStartKey"] = result["LastEvaluatedKey"]

    return json_response(200, {"count": len(chargers), "chargers": chargers})
