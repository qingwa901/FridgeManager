from __future__ import annotations

from fastapi import APIRouter

from function.history_service import HistoryService


class HistoryApi:
    """输入记录：输入过的每样东西（带种类、位置）和每个位置，删除食材后也保留，用于下拉建议和自动填写。"""

    def __init__(self, history: HistoryService):
        self.history = history
        self.router = APIRouter(prefix="/api/history")
        r = self.router
        r.add_api_route("", self.list_history, methods=["GET"])
        r.add_api_route("/locations", self.list_locations, methods=["GET"])
        r.add_api_route("/locations/{name}", self.forget_location, methods=["DELETE"], status_code=204)
        r.add_api_route("/{name}", self.forget, methods=["DELETE"], status_code=204)

    def list_history(self):
        """[{name, category, location, use_count, last_used}]，最近用过的在前。"""
        return self.history.list()

    def forget(self, name: str):
        """删除一条名称记录（比如打错的名字），不影响冰箱里的食材。"""
        self.history.forget(name)

    def list_locations(self):
        """[{name, use_count, last_used}]，最近用过的在前。"""
        return self.history.locations()

    def forget_location(self, name: str):
        """删除一条位置记录，不影响冰箱里的食材。"""
        self.history.forget_location(name)
