from flask import Response, flash, jsonify, redirect, render_template, request

from bibtex import reference_to_bibtex, references_to_bibtex
from config import app, test_env
from db_helper import reset_db
from doi import fetch_doi
from repositories.references_repository import (create_reference,
                                                get_references,
                                                remove_reference,
                                                update_reference)
from util import UserInputError

app.add_template_filter(reference_to_bibtex, "bibtex")

@app.route("/")
def index():
    references = get_references()
    return render_template("index.html", references=references)


def prefill_from_doi(doi):
    if not doi:
        return {}
    try:
        return fetch_doi(doi)
    except UserInputError as error:
        flash(str(error))
        return {}


@app.route("/create_reference")
def new():
    ref_type = request.args.get("r_type")

    try:
        author_count = max(1, min(int(request.args.get("author_count", 1)), 10))
    except (TypeError, ValueError):
        author_count = 1

    prefill = prefill_from_doi(request.args.get("doi"))
    if prefill:
        ref_type = prefill["r_type"]
        author_count = max(1, len(prefill["authors"]))

    return render_template(
        "new_reference.html",
        ref_type=ref_type,
        author_count=author_count,
        prefill=prefill,
    )


@app.route("/create_reference", methods=["POST"])
def reference_creation():
    ref_type = request.form.get("r_type")

    try:
        create_reference(ref_type, request.form)
        return redirect("/")
    except Exception as error:
        flash(str(error))
        author_count = max(1, len(request.form.getlist("author")))
        return redirect(
            f"/create_reference?r_type={ref_type}&author_count={author_count}"
        )


@app.route("/remove_reference")
def remove_reference_page():
    references = get_references()
    return render_template(
        "remove_reference.html",
        references=references,
    )


@app.route("/remove_reference/<int:reference_id>", methods=["POST"])
def reference_removal(reference_id):
    remove_reference(reference_id)
    return redirect("/")


@app.route("/modify_reference/<int:reference_id>", methods=["GET", "POST"])
def modify_reference(reference_id):
    reference = next(
        (item for item in get_references() if item.id == reference_id),
        None,
    )

    if reference is None:
        flash("Reference not found")
        return redirect("/")

    if request.method == "POST":
        try:
            update_reference(reference_id, request.form)
            return redirect("/")
        except Exception as error:
            flash(str(error))
            return render_template(
                "modify_reference.html",
                reference=reference,
                form_data=request.form,
            )

    return render_template("modify_reference.html", reference=reference)


@app.route("/filter")
def filter_references():
    references = get_references(request.args)
    return render_template("filter.html", references=references)


@app.route("/references.bib")
def export_bibtex():
    content = references_to_bibtex(get_references(request.args))
    return Response(
        content,
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": "attachment; filename=references.bib"},
    )

if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({ 'message': "db reset" })
