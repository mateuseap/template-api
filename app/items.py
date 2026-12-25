"""An example from end to end: a table and an API. Replace it with what the project is about."""

from itertools import count
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, StringConstraints

from . import db

router = APIRouter(prefix="/items", tags=["items"])
Id = Annotated[int, Path(ge=1, le=999_999_999)]


class NewItem(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class Change(BaseModel):
    done: bool


class Item(BaseModel):
    id: int
    text: str
    done: bool


memory: dict[int, dict] = {}  # only without a database, and only until the next restart
numbers = count(1)


@router.get("")
def list_items() -> list[Item]:
    return db.rows("select id, text, done from item order by id") if db.pool else list(memory.values())


@router.post("", status_code=201)
def add_item(new: NewItem) -> Item:
    if db.pool:
        return db.rows("insert into item (text) values (%s) returning id, text, done", new.text)[0]
    item = {"id": next(numbers), "text": new.text, "done": False}
    memory[item["id"]] = item
    return item


@router.patch("/{id}")
def tick_item(id: Id, change: Change) -> Item:
    if db.pool:
        return found(db.rows("update item set done = %s where id = %s returning id, text, done", change.done, id))
    return found([memory[id].update(done=change.done) or memory[id]] if id in memory else [])


@router.delete("/{id}", status_code=204)
def remove_item(id: Id) -> None:
    found(db.rows("delete from item where id = %s returning id", id) if db.pool else [memory.pop(id)] if id in memory else [])


def found(rows):
    if not rows:
        raise HTTPException(404, "It is not there any more.")
    return rows[0]
