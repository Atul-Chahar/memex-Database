"""Simple notification system for daemon alerts."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Notification:
    title: str
    message: str
    severity: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    read: bool = False


class NotificationSystem:
    def __init__(self, max_notifications: int = 100):
        self.notifications: list[Notification] = []
        self.max = max_notifications

    def add(self, title: str, message: str, severity: str = "info"):
        notification = Notification(
            title=title,
            message=message,
            severity=severity,
        )
        self.notifications.append(notification)
        if len(self.notifications) > self.max:
            self.notifications = self.notifications[-self.max:]

    def get_all(self, unread_only: bool = False) -> list[dict]:
        matching = self.notifications
        if unread_only:
            matching = [n for n in matching if not n.read]
        return [
            {
                "index": i,
                "title": n.title,
                "message": n.message,
                "severity": n.severity,
                "timestamp": n.timestamp,
                "read": n.read,
            }
            for i, n in enumerate(self.notifications)
            if n in matching
        ]

    def mark_read(self, index: int):
        if 0 <= index < len(self.notifications):
            self.notifications[index].read = True

    def clear(self):
        self.notifications.clear()
