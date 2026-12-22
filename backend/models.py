"""Keep the original sensor_log table readable without destructive migrations."""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

from telemetry import CHANNELS

db = SQLAlchemy()


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)


class SensorLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mq2 = db.Column(db.Float)
    mq3 = db.Column(db.Float)
    mq5 = db.Column(db.Float)
    mq7 = db.Column(db.Float)
    mq135 = db.Column(db.Float)
    prediction = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=utc_now)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    detail = db.relationship(
        "SampleDetail", uselist=False, lazy="joined", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            **{key: getattr(self, key) for key in CHANNELS},
            "prediction": self.prediction,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "time_utc": self.timestamp.isoformat(timespec="milliseconds") + "Z",
            "source": self.detail.source if self.detail else "legacy",
            "model": self.detail.model if self.detail else "legacy",
            "score": self.detail.score if self.detail else None,
        }


class SampleDetail(db.Model):
    log_id = db.Column(db.Integer, db.ForeignKey("sensor_log.id"), primary_key=True)
    source = db.Column(db.String(16), nullable=False, index=True)
    model = db.Column(db.String(16), nullable=False)
    score = db.Column(db.Float, nullable=False)
