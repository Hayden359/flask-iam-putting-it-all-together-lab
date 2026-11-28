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

        try:

            user = User(
                username=data.get("username"),
                bio=data.get("bio"),
                image_url=data.get("image_url")
            )

            # Most Flatiron labs use a password_hash setter
            user.password_hash = data.get("password")

            db.session.add(user)
            db.session.commit()

            session["user_id"] = user.id

            return (
                UserSchema().dump(user),
                201
            )

        except (ValueError, IntegrityError):

            db.session.rollback()

            return {
                "errors":
                ["validation errors"]
            }, 422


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
            200
        )


class Login(Resource):

    def post(self):

        data = request.get_json()

        user = (
            User.query
            .filter(
                User.username ==
                data.get("username")
            )
            .first()
        )

        if (
            user and
            user.authenticate(
                data.get("password")
            )
        ):

            session["user_id"] = (
                user.id
            )

            return (
                UserSchema()
                .dump(user),
                200
            )

        return {
            "error":
            "Unauthorized"
        }, 401


class Logout(Resource):

    def delete(self):

        if not session.get(
            "user_id"
        ):

            return {
                "error":
                "Unauthorized"
            }, 401

        session.pop(
            "user_id",
            None
        )

        return {}, 204


class RecipeIndex(Resource):

    def get(self):

        user_id = session.get(
            "user_id"
        )

        if not user_id:

            return {
                "error":
                "Unauthorized"
            }, 401

        recipes = (
            Recipe.query
            .filter(
                Recipe.user_id ==
                user_id
            )
            .all()
        )

        return (
            RecipeSchema(
                many=True
            ).dump(recipes),
            200
        )

    def post(self):

        user_id = session.get(
            "user_id"
        )

        if not user_id:

            return {
                "error":
                "Unauthorized"
            }, 401

        data = request.get_json()

        try:

            recipe = Recipe(
                title=data.get("title"),
                instructions=data.get(
                    "instructions"
                ),
                minutes_to_complete=
                data.get(
                    "minutes_to_complete"
                ),
                user_id=user_id
            )

            db.session.add(
                recipe
            )

            db.session.commit()

            return (
                RecipeSchema()
                .dump(recipe),
                201
            )

        except (
            ValueError,
            IntegrityError
        ):

            db.session.rollback()

            return {
                "errors":
                ["validation errors"]
            }, 422


api.add_resource(
    Signup,
    "/signup"
)

api.add_resource(
    CheckSession,
    "/check_session"
)

api.add_resource(
    Login,
    "/login"
)

api.add_resource(
    Logout,
    "/logout"
)

api.add_resource(
    RecipeIndex,
    "/recipes"
)


if __name__ == "__main__":
    app.run(
        port=5555,
        debug=True
    )