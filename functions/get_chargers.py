from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    params = event.get("queryStringParameters") or {}

    town = normalize_town(params.get("town"))
    show_all = params.get("all") == "true"

    # Prikaz svih punjaca u Srbiji
    if show_all:
        read = table.scan
        options = {}

    # Pretraga punjaca po gradu
    elif town:
        read = table.query
        options = {
            "IndexName": "TownIndex",
            "KeyConditionExpression": Key("town").eq(town),
        }

    # Nije prosledjen nijedan parametar za pretragu
    else:
        return json_response(400, {
            "error": "Missing town parameter"
        })

    chargers = []

    while True:
        result = read(**options)
        chargers.extend(result["Items"])

        if not result.get("LastEvaluatedKey"):
            break

        options["ExclusiveStartKey"] = result["LastEvaluatedKey"]

    return json_response(200, {
        "count": len(chargers),
        "chargers": chargers
    })