from flask import Flask, request, jsonify
import grpc
import json
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route("/tools/get_product_catalog", methods=["GET"])  # optional category_filter query param
def get_product_catalog():
    try:
        category_filter = request.args.get("category_filter", "")
        # conn = grpc.insecure_channel('productcatalogservice:3550')
        products = [
            {
                "id": "OLJCESPC7Z",
                "name": "Vintage Typewriter",
                "description": "This typewriter looks good in your living room.",
                "price_usd": {"currency_code": "USD", "units": 67, "nanos": 990000000},
                "categories": ["vintage", "office"],
            },
            {
                "id": "66VCHSJNUP",
                "name": "Vintage Camera Lens",
                "description": "You won't have a camera to use it and it probably doesn't work anyway.",
                "price_usd": {"currency_code": "USD", "units": 12, "nanos": 490000000},
                "categories": ["photography", "vintage"],
            },
        ]
        if category_filter:
            products = [
                p for p in products if category_filter.lower() in [c.lower() for c in p.get("categories", [])]
            ]
        return jsonify({"products": products, "total": len(products)})
    except Exception as e:
        logger.exception("get_product_catalog failed")
        return jsonify({"error": str(e), "products": []}), 500


@app.route("/tools/get_user_cart", methods=["GET"])  # expects user_id query param
def get_user_cart():
    try:
        user_id = request.args.get("user_id", "anonymous")
        cart_data = {
            "user_id": user_id,
            "items": [
                {"product_id": "OLJCESPC7Z", "quantity": 1},
                {"product_id": "66VCHSJNUP", "quantity": 2},
            ],
        }
        return jsonify(cart_data)
    except Exception as e:
        logger.exception("get_user_cart failed")
        return jsonify({"error": str(e), "user_id": user_id, "items": []}), 500


@app.route("/tools/get_recommendations", methods=["GET"])  # expects user_id
def get_recommendations():
    try:
        user_id = request.args.get("user_id", "anonymous")
        recommendations = ["L9ECAV7KIM", "1YMWWN1N4O", "0PUK6V6EV0"]
        return jsonify({"user_id": user_id, "recommended_product_ids": recommendations})
    except Exception as e:
        logger.exception("get_recommendations failed")
        return jsonify({"error": str(e), "recommendations": []}), 500


@app.route("/tools/get_currency_conversion", methods=["GET"])  # expects from_code,to_code,amount
def get_currency_conversion():
    try:
        from_code = request.args.get("from_code", "USD")
        to_code = request.args.get("to_code", "EUR")
        amount = float(request.args.get("amount", "1.0"))
        rate = 0.85 if to_code == "EUR" else 1.0
        converted_amount = amount * rate
        return jsonify(
            {
                "from_currency": from_code,
                "to_currency": to_code,
                "original_amount": amount,
                "converted_amount": converted_amount,
                "exchange_rate": rate,
            }
        )
    except Exception as e:
        logger.exception("get_currency_conversion failed")
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])  # simple health endpoint
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081)

