#!/usr/bin/env python3

from flask import request, session
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from config import app, db, api
from models import (
    User,
    Recipe,
    UserSchema,
    RecipeSchema
)


class Signup(Resource):

    def post(self):

        data = request.get_json()

        if not data:
            return {
                "error": "Invalid request"
            }, 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return {
                "error":
                "username and password required"
            }, 400

        try:

            new_user = User(
                username=username,
                password=password
            )

            db.session.add(new_user)
            db.session.commit()

            session["user_id"] = new_user.id

            return (
                UserSchema().dump(new_user),
                201
            )

        except IntegrityError:

            db.session.rollback()

            return {
                "error":
                "Username already exists"
            }, 400


class CheckSession(Resource):

    def get(self):

        user_id = session.get(
            "user_id"
        )

        if not user_id:

            return {
                "error":
                "Unauthorized"
            }, 401

        user = db.session.get(
            User,
            user_id
        )

        if not user:

            return {
                "error":
                "Unauthorized"
            }, 401

        return (
            UserSchema().dump(user),
         