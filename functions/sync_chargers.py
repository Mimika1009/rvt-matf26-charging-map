import json
import os
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation

from functions.db import table
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"
MAX_RESULTS = 10000


def fetch_chargers():
    """Fetch the Serbian chargers from OCM; only the Lambda knows the key."""
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": MAX_RESULTS,
        "compact": "true",
        "verbose": "false",
    }
    request = urllib.request.Request(
        OCM_URL + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "ev-chargers-matf/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            chargers = json.load(response, parse_float=Decimal)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"OCM HTTP greška: {error.code}") from None
    except (urllib.error.URLError, TimeoutError):
        raise RuntimeError("OCM nije dostupan") from None

    # Never delete old data based on a broken or possibly truncated response.
    if not isinstance(chargers, list) or not chargers:
        raise RuntimeError("OCM nije vratio očekivanu nepraznu listu")
    if len(chargers) >= MAX_RESULTS:
        raise RuntimeError("OCM dostigao ograničenje broja rezultata; potreban je drugi način preuzimanja")
    return chargers


def to_item(charger):
    """Convert OCM JSON to a DynamoDB item, keeping only needed fields."""
    address = charger.get("AddressInfo") or {}
    charger_id = charger.get("ID")
    if charger_id is None:
        return None

    try:
        latitude = Decimal(str(address.get("Latitude")))
        longitude = Decimal(str(address.get("Longitude")))
        if not latitude.is_finite() or not longitude.is_finite():
            return None
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            return None
    except (InvalidOperation, TypeError, ValueError):
        return None

    return {
        "chargerId": str(charger_id),
        "town": town_from_address(address),
        "townRaw": address.get("Town"),
        "title": address.get("Title"),
        "addressLine1": address.get("AddressLine1"),
        "postcode": address.get("Postcode"),
        "latitude": latitude,
        "longitude": longitude,
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified"),
    }


def stored_ids():
    """Read all current IDs (only the primary key is needed)."""
    ids = set()
    options = {"ProjectionExpression": "chargerId", "ConsistentRead": True}
    while True:
        result = table.scan(**options)
        ids.update(item["chargerId"] for item in result["Items"])
        if not result.get("LastEvaluatedKey"):
            return ids
        options["ExclusiveStartKey"] = result["LastEvaluatedKey"]


def handler(event, context):
    chargers = fetch_chargers()
    items = {}
    for charger in chargers:
        item = to_item(charger)
        if item is not None:
            items[item["chargerId"]] = item

    if not items:
        raise RuntimeError("Nema punjača sa validnim ID-jem i koordinatama")

    # Delete obsolete IDs only after we have downloaded and processed the data.
    old_ids = stored_ids()
    with table.batch_writer() as batch:
        for item in items.values():
            batch.put_item(Item=item)

    removed = old_ids - items.keys()
    with table.batch_writer() as batch:
        for charger_id in removed:
            batch.delete_item(Key={"chargerId": charger_id})

    result = {"written": len(items), "removed": len(removed),
              "skipped": len(chargers) - len(items)}
    print(result)
    return result
