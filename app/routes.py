"""Controllers: handle HTTP, call the repository, render templates. No SQL here."""
import socket

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from .repositories import parse_product_form

bp = Blueprint("inventory", __name__)


def repo():
    return current_app.repo


@bp.route("/")
def index():
    search = request.args.get("q", "").strip()
    products = repo().list_all(search)
    stats = {
        "count": len(products),
        "units": sum(p["quantity"] for p in products),
        "low": sum(1 for p in products if p["quantity"] <= p["reorder_level"]),
        "value": sum(p["price"] * p["quantity"] for p in products),
    }
    return render_template("index.html", products=products, stats=stats, search=search)


@bp.route("/products/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        try:
            repo().add(parse_product_form(request.form))
            flash("Product added.", "success")
            return redirect(url_for(".index"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("form.html", product=request.form, title="Add product")


@bp.route("/products/<int:pid>/edit", methods=["GET", "POST"])
def edit(pid):
    product = repo().get(pid) or abort(404)
    if request.method == "POST":
        try:
            repo().update(pid, parse_product_form(request.form))
            flash("Product updated.", "success")
            return redirect(url_for(".index"))
        except ValueError as e:
            flash(str(e), "error")
            product = request.form
    return render_template("form.html", product=product, title="Edit product")


@bp.route("/products/<int:pid>/delete", methods=["POST"])
def delete(pid):
    repo().delete(pid)
    flash("Product deleted.", "success")
    return redirect(url_for(".index"))


@bp.route("/products/<int:pid>/stock", methods=["POST"])
def stock(pid):
    repo().get(pid) or abort(404)
    try:
        qty = int(request.form.get("qty", 0))
        if qty <= 0:
            raise ValueError("Quantity must be a positive number")
        change = qty if request.form.get("type") == "in" else -qty
        repo().adjust_stock(pid, change, request.form.get("note", "").strip())
        flash(f"Stock {'added' if change > 0 else 'removed'}: {qty} unit(s).", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for(".index"))


@bp.route("/transactions")
def transactions():
    return render_template("transactions.html", transactions=repo().list_transactions())


@bp.route("/health")
def health():
    """Proves the web container can reach the database container."""
    try:
        repo().list_all()
        return {"status": "ok", "database": "connected", "container": socket.gethostname()}
    except Exception as e:
        return {"status": "error", "database": str(e)}, 503
