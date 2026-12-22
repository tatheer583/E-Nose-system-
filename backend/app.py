"""Local dashboard and sensor API."""

import os
from hmac import compare_digest
from pathlib import Path

from flask import Flask, Response, jsonify, request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from alerts import AlertManager
from config import settings
from history import SOURCES, export_csv, summarize, window
from ml_core import MLCore
from models import SampleDetail, SensorLog, db
from telemetry import ADC_MAX, CHANNELS, readings


def create_app(overrides=None):
    app = Flask(
        __name__,
        static_folder=str(Path(__file__).resolve().parents[1] / "frontend"),
        static_url_path="",
    )
    app.config.from_mapping(settings())
    app.config.update(overrides or {})
    db.init_app(app)
    model = MLCore(app.config["DATASET"])
    events = AlertManager()
    with app.app_context():
        db.create_all()

    @app.get("/")
    @app.get("/dashboard.html")
    def dashboard():
        return app.send_static_file("dashboard.html")

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1 FROM sensor_log LIMIT 1"))
        except SQLAlchemyError:
            return jsonify(status="unavailable"), 503
        return jsonify(
            status="healthy",
            service="E-Nose API",
            model=model.source,
            training_rows=model.samples,
            write_key_required=bool(app.config["WRITE_KEY"]),
        )

    @app.get("/metadata")
    def metadata():
        return jsonify(
            channels=CHANNELS,
            units="ADC counts",
            minimum=0,
            maximum=ADC_MAX,
            labels=model.model.classes_.tolist(),
            source_types=SOURCES,
            model=model.source,
        )

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify(error="Payload exceeds size limit"), 413

    @app.post("/sensor-data")
    def receive():
        key = app.config["WRITE_KEY"]
        supplied = request.headers.get("X-API-Key", "")
        if key and not compare_digest(key.encode(), supplied.encode()):
            return jsonify(error="Invalid write key"), 401
        try:
            values = readings(request.get_json(silent=True))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        source = request.json.get("source", "api")
        if source not in SOURCES:
            return jsonify(error="Unsupported source"), 400
        prediction, score = model.classify(values)
        row = SensorLog(
            **values,
            prediction=prediction,
            detail=SampleDetail(source=source, model=model.source, score=score),
        )
        try:
            db.session.add(row)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Could not save reading")
            return jsonify(error="Could not save reading"), 503
        if source in ("api", "serial"):
            events.check_and_notify(prediction, values)
        return jsonify(status="success", **row.to_dict()), 201

    @app.get("/current-status")
    def current():
        row = SensorLog.query.order_by(SensorLog.id.desc()).first()
        if row is None:
            return jsonify(message="No data available"), 404
        return jsonify(row.to_dict())

    @app.get("/history")
    def history():
        try:
            rows = window(request.args)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify([row.to_dict() for row in rows])

    @app.get("/history.csv")
    def download():
        try:
            rows = window(request.args, default=500, maximum=10000)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return Response(
            export_csv(rows),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=enose.csv"},
        )

    @app.get("/summary")
    def summary():
        try:
            return jsonify(summarize(window(request.args)))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
