from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from .bots import SLIDERS, BotError, bot_rows, create_bot, form_sliders, get_bot, parse_bot
from .radar import radar

bp = Blueprint(
    "builder",
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/builder-static",
)


def get_db():
    return current_app.config["DB"]


def render_bot_form(form, error=None):
    chart = radar(form_sliders(form))
    sprites = [
        "sprite1.png",
        "sprite2.png",
        "sprite3.png",
        "sprite4.png",
        "sprite5.png",
        "sprite6.png",
        "sprite7.png",
        "sprite8.png",
    ]
    return render_template(
        "builder/new_bot.html", form=form, error=error, sliders=SLIDERS, chart=chart, sprites=sprites
    )


@bp.get("/builder")
def bots():
    return render_template(
        "builder/bots.html", bots=list(get_db().bots.find({"owner": {"$ne": None}}).sort("name", 1))
    )


@bp.get("/builder/mine")
def my_bots():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("builder/bots.html", rows=bot_rows(get_db(), session["user"]), mine=True)


@bp.get("/builder/new")
def new_bot():
    if "user" not in session:
        return redirect(f"/login?next={request.path}")
    return render_bot_form({})


@bp.post("/builder/new")
def create():
    if "user" not in session:
        return redirect(f"/login?next={request.path}")
    try:
        bot_id = create_bot(get_db(), parse_bot({**request.form.to_dict(), "owner": session["user"]}))
    except BotError as error:
        return render_bot_form(request.form, str(error)), 400
    return redirect(url_for("builder.bot_detail", bot_id=bot_id))


@bp.get("/builder/<bot_id>")
def bot_detail(bot_id):
    bot = get_bot(get_db(), bot_id)
    if bot is None:
        abort(404)
    chart = radar(bot.get("sliders", {}))
    return render_template("builder/bot.html", bot=bot, sliders=SLIDERS, chart=chart)
