#=================flask code starts here
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, flash
import pymysql
from datetime import date
import os

app = Flask(__name__)
app.secret_key = 'welcome'  # change this for production

from pymysql import OperationalError

#-----------------------------------
# Global category list for dropdowns
#-----------------------------------

CATEGORIES = [
    "Politics",
    "Sports",
    "Business",
    "Technology",
    "Entertainment",
    "World",
    "Others"
]

def get_connection():
    try:
        return pymysql.connect(
            host='YOUR_RDS_ENDPOINT_HERE',
            port=3306,
            user='YOUR_DB_USERNAME_HERE',
            password='YOUR_DB_PASSWORD_HERE',
            database='newsblog',
            charset='utf8'
        )



@app.route('/DetailNews', methods=['GET', 'POST'])
def DetailNews():
    if request.method == 'GET':
        post_id = request.args.get('t1')
        content = ""
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select content FROM post where post_id=%s", (post_id,))
            rows = cur.fetchall()
            for row in rows:
                content = row[0]
                break
        content = content.replace("\n", "<br/>")
        #content = content.replace("\r", "<br/>")
        output = '<br/><br/><center><img src="static/news/' + str(post_id) + '.jpg" height="200" width="600"/>'
        output += '<p align="justify"><font size="3" style="font-family: Comic Sans MS" color="black">' + content + '</p>'
        return render_template('UserScreen.html', msg=output)


@app.route('/SearchNewsAction', methods=['GET', 'POST'])
def SearchNewsAction():
    if request.method == 'POST':
        category = request.form['t1']
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Post ID</th>'
        output += '<th><font size="3" color="black">Title</th>'
        output += '<th><font size="3" color="black">Category</th>'
        output += '<th><font size="3" color="black">Published Date</th>'
        output += '<th><font size="3" color="black">Admin Name</th>'
        output += '<th><font size="3" color="black">View Detailed News</th></tr>'
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select * FROM post where news_category=%s", (category,))
            rows = cur.fetchall()
            for row in rows:
                output += '<td><font size="3" color="black">' + str(row[0]) + '</td><td><font size="4" color="green">' + str(row[1]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[2]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[4]) + '</td><td><font size="4" color="green">' + str(row[5]) + '</td>'
                output += '<td><a href=\'DetailNews?t1=' + str(row[0]) + '\'><font size=3 color=blue>Click for Details</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        return render_template('UserScreen.html', msg=output)


@app.route('/SearchNews', methods=['GET', 'POST'])
def SearchNews():
    return render_template('SearchNews.html', msg='')


@app.route('/ViewNews', methods=['GET', 'POST'])
def ViewNews():
    if request.method == 'GET':
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Post ID</th>'
        output += '<th><font size="3" color="black">Title</th>'
        output += '<th><font size="3" color="black">Category</th>'
        output += '<th><font size="3" color="black">Published Date</th>'
        output += '<th><font size="3" color="black">Admin Name</th>'
        output += '<th><font size="3" color="black">View Detailed News</th></tr>'
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select * FROM post")
            rows = cur.fetchall()
            for row in rows:
                output += '<td><font size="3" color="black">' + str(row[0]) + '</td><td><font size="4" color="green">' + str(row[1]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[2]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[4]) + '</td><td><font size="4" color="green">' + str(row[5]) + '</td>'
                output += '<td><a href=\'DetailNews?t1=' + str(row[0]) + '\'><font size=3 color=blue>Click for Details</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        return render_template('UserScreen.html', msg=output)


@app.route('/UpdatePostAction', methods=['GET'])
def UpdatePostAction():
    # Admin guard
    username = session.get("username")
    role = session.get("role")
    if not username or role != "Admin":
        return redirect(url_for('adminLogin'))

    # Get post id from query string (UpdatePostAction?t1=...)
    post_id = request.args.get('t1')

    con = get_connection()
    if con is None:
        flash("Cannot connect to database. Please try again later.", "error")
        return redirect(url_for('UpdatePost'))

    with con:
        cur = con.cursor()
        # Only allow editing posts that belong to this admin
        cur.execute(
            "SELECT post_title, news_category, content FROM post WHERE post_id=%s AND admin_name=%s",
            (post_id, username)
        )
        row = cur.fetchone()

        if not row:
            flash("Selected post not found or not owned by you.", "error")
            return redirect(url_for('UpdatePost'))

        title, category, content = row

    # Render the update form with all the existing data
    return render_template(
        'UpdatePost.html',
        post_id=str(post_id),
        title=title,
        category=category,
        categories=CATEGORIES,
        content=content
    )


@app.route('/UpdatePost', methods=['GET', 'POST'])
def UpdatePost():
    if request.method == 'GET':
        username = session.get("username")
        role = session.get("role")
        if not username or role != "Admin":
            return redirect(url_for('adminLogin'))
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Post ID</th>'
        output += '<th><font size="3" color="black">Title</th>'
        output += '<th><font size="3" color="black">Category</th>'
        output += '<th><font size="3" color="black">Published Date</th>'
        output += '<th><font size="3" color="black">Admin Name</th>'
        output += '<th><font size="3" color="red">Click to Update</th></tr>'
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select * FROM post where admin_name=%s", (username,))
            rows = cur.fetchall()
            for row in rows:
                output += '<td><font size="3" color="black">' + str(row[0]) + '</td><td><font size="4" color="green">' + str(row[1]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[2]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[4]) + '</td><td><font size="4" color="green">' + str(row[5]) + '</td>'
                output += '<td><a href=\'UpdatePostAction?t1=' + str(row[0]) + '\'><font size=3 color=red>Update</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        return render_template('AdminScreen.html', msg=output)

@app.route('/EditPostAction', methods=['POST'])
def EditPostAction():
    username = session.get("username")
    role = session.get("role")
    if not username or role != "Admin":
        return redirect(url_for('adminLogin'))

    # Values from the form
    post_id = request.form['t1']
    new_title = request.form.get('title', '').strip()
    new_category = request.form.get('category', '').strip()
    new_content = request.form.get('t2', '')  # can be blank

    # 1) Optional new image upload
    new_image = request.files.get('new_image')
    if new_image and new_image.filename != "":
        news_dir = os.path.join(app.root_path, "static", "news")
        os.makedirs(news_dir, exist_ok=True)
        image_path = os.path.join(news_dir, f"{post_id}.jpg")
        new_image.save(image_path)

    # 2) Update DB (title, category, content)
    con = get_connection()
    if con is None:
        flash("DB connection failed while updating post.", "error")
        return redirect(url_for('UpdatePost'))

    with con:
        cur = con.cursor()
        sql = """
            UPDATE post
            SET post_title=%s, news_category=%s, content=%s
            WHERE post_id=%s AND admin_name=%s
        """
        cur.execute(sql, (new_title, new_category, new_content, post_id, username))
        con.commit()
        updated = cur.rowcount

    # 3) Flash messages based on result
    if updated == 1:
        if new_content.strip() == "":
            flash("Post updated. Note: content is now empty.", "warning")
        else:
            flash("Post updated successfully.", "success")
    else:
        flash("No post was updated. It may not belong to you.", "error")

    return redirect(url_for('UpdatePost'))


@app.route('/DeletePostAction', methods=['GET', 'POST'])
def DeletePostAction():
    if request.method == 'GET':
        username = session.get("username")
        role = session.get("role")
        if not username or role != "Admin":
            return redirect(url_for('adminLogin'))
        post_id = request.args.get('t1')
        output = "<font size=3 color=red>Database error occured</font>"
        db_connection = get_connection()
        db_cursor = db_connection.cursor()
        # Only allow deleting posts owned by this admin
        student_sql_query = "delete from post where post_id=%s and admin_name=%s"
        db_cursor.execute(student_sql_query, (post_id, username))
        db_connection.commit()
        print(db_cursor.rowcount, "Record Deleted")
        if db_cursor.rowcount == 1:
            output = "<font size=3 color=blue>Selected post id News successfully deleted</font>"
        return render_template('AdminScreen.html', msg=output)


@app.route('/DeletePost', methods=['GET', 'POST'])
def DeletePost():
    if request.method == 'GET':
        username = session.get("username")
        role = session.get("role")
        if not username or role != "Admin":
            return redirect(url_for('adminLogin'))
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Post ID</th>'
        output += '<th><font size="3" color="black">Title</th>'
        output += '<th><font size="3" color="black">Category</th>'
        output += '<th><font size="3" color="black">Published Date</th>'
        output += '<th><font size="3" color="black">Admin Name</th>'
        output += '<th><font size="3" color="red">Click to Delete</th></tr>'
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select * FROM post where admin_name=%s", (username,))
            rows = cur.fetchall()
            for row in rows:
                output += '<td><font size="3" color="black">' + str(row[0]) + '</td><td><font size="4" color="green">' + str(row[1]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[2]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[4]) + '</td><td><font size="4" color="green">' + str(row[5]) + '</td>'
                output += '<td><a href=\'DeletePostAction?t1=' + str(row[0]) + '\'><font size=3 color=red>Delete</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        return render_template('AdminScreen.html', msg=output)


@app.route('/CreatePostAction', methods=['GET', 'POST'])
def CreatePostAction():
    if request.method == 'POST':
        # Only admins can create posts
        username = session.get("username")
        role = session.get("role")
        if not username or role != "Admin":
            return redirect(url_for('adminLogin'))

        # Read form fields
        title = request.form['t1']
        category = request.form['t2']
        content = request.form['t3']
        content = content.replace("'", "")
        data_file = request.files['t4']
        data = data_file.read()

        # Step 1: get next post_id
        con = get_connection()
        if con is None:
            return render_template(
                'AdminScreen.html',
                msg="<font size=3 color=red>DB connection failed.</font>"
            )

        with con:
            cur = con.cursor()
            cur.execute("select max(post_id) FROM post")
            row = cur.fetchone()
            if row and row[0] is not None:
                name = int(row[0]) + 1
            else:
                name = 1

        name_str = str(name)

        # Step 2: make sure static/news directory exists
        news_dir = os.path.join(app.root_path, "static", "news")
        os.makedirs(news_dir, exist_ok=True)

        # Step 3: save image as <post_id>.jpg under static/news
        image_path = os.path.join(news_dir, name_str + ".jpg")
        if os.path.exists(image_path):
            os.remove(image_path)
        with open(image_path, "wb") as file:
            file.write(data)

        # Step 4: insert the new post record into DB
        dd = str(date.today())
        db_connection = get_connection()
        if db_connection is None:
            return render_template(
                'AdminScreen.html',
                msg="<font size=3 color=red>DB connection failed.</font>"
            )

        db_cursor = db_connection.cursor()
        sql = "INSERT INTO post VALUES(%s,%s,%s,%s,%s,%s)"
        db_cursor.execute(sql, (name, title, category, content, dd, username))
        db_connection.commit()

        if db_cursor.rowcount == 1:
            output = "<font size=3 color=blue>News article successfully published</font>"
        else:
            output = "<font size=3 color=red>Database error occurred</font>"

        return render_template('AdminScreen.html', msg=output)


@app.route('/CreatePost', methods=['GET', 'POST'])
def createPost():
    username = session.get("username")
    role = session.get("role")
    if not username or role != "Admin":
        return redirect(url_for('adminLogin'))
    return render_template('CreatePost.html', msg='', categories=CATEGORIES)



@app.route('/index', methods=['GET', 'POST'])
def index():
    return render_template('index.html', msg='')


@app.route('/', methods=['GET', 'POST'])
def home():
    return render_template('index.html', msg='')
    # or: return redirect(url_for('index'))


@app.route('/AdminLogin', methods=['GET', 'POST'])
def adminLogin():
    return render_template('AdminLogin.html', msg='')


@app.route('/Register', methods=['GET', 'POST'])
def register():
    return render_template('Register.html', msg='')


@app.route('/Contactus', methods=['GET', 'POST'])
def contactus():
    return render_template('Contactus.html', msg='')


@app.route('/Aboutus', methods=['GET', 'POST'])
def aboutus():
    return render_template('Aboutus.html', msg='')


@app.route('/RegisterAction', methods=['GET', 'POST'])
def RegisterAction():
    if request.method == 'POST':
        username = request.form['t1']
        password = request.form['t2']
        contact = request.form['t3']
        email = request.form['t4']
        address = request.form['t5']
        utype = request.form['t6']
        output = "none"

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select username FROM register where username=%s", (username,))
            row = cur.fetchone()
            if row:
                output = username + " Username already exists"

        if output == "none":
            db_connection = get_connection()
            db_cursor = db_connection.cursor()
            student_sql_query = "INSERT INTO register VALUES(%s,%s,%s,%s,%s,%s)"
            db_cursor.execute(student_sql_query, (username, password, contact, email, address, utype))
            db_connection.commit()
            print(db_cursor.rowcount, "Record Inserted")
            if db_cursor.rowcount == 1:
                output = "<font size=3 color=blue>Signup process completed. Login to perform News Blog Activities</font>"
        return render_template('Register.html', msg=output)

@app.route('/UserLogin', methods=['GET'])
@app.route('/userlogin', methods=['GET'])   # optional extra aliases
def userLogin():
    return render_template('UserLogin.html', msg='')



@app.route('/UserLoginAction', methods=['GET', 'POST'])
def UserLoginAction():
    if request.method == 'POST':
        username = request.form['t1']
        password = request.form['t2']
        status = "none"
        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("select * FROM register where username=%s and password=%s and usertype=%s",
                        (username, password, "User"))
            row = cur.fetchone()
            if row:
                status = "success"
        if status == "success":
            session["username"] = username
            session["role"] = "User"
            return render_template('UserScreen.html', msg="<font size=3 color=blue>Welcome " + username + "</font>")
        else:
            return render_template('UserLogin.html', msg="<font size=3 color=red>Invalid login details</font>")


@app.route('/AdminLoginAction', methods=['GET', 'POST'])
def adminLoginAction():
    if request.method == 'POST':
        username = request.form['t1']
        password = request.form['t2']
        status = "none"

        con = get_connection()
        if con is None:
            # DB is not reachable – show friendly error, no 500
            return render_template(
                'AdminLogin.html',
                msg="<font size=3 color=red>Cannot connect to database. Please try again later.</font>"
            )

        with con:
            cur = con.cursor()
            try:
                cur.execute(
                    "select * FROM register where username=%s and password=%s and usertype=%s",
                    (username, password, "Admin")
                )
                row = cur.fetchone()
                if row:
                    status = "success"
            except Exception as e:
                print("Query error in AdminLoginAction:", e)
                return render_template(
                    'AdminLogin.html',
                    msg="<font size=3 color=red>Database error while checking credentials.</font>"
                )

        if status == "success":
            session["username"] = username
            session["role"] = "Admin"
            return render_template(
                'AdminScreen.html',
                msg="<font size=3 color=blue>Welcome " + username + "</font>"
            )
        else:
            return render_template(
                'AdminLogin.html',
                msg="<font size=3 color=red>Invalid login details</font>"
            )


@app.route('/Logout')
def Logout():
    session.clear()
    return render_template('index.html', msg='')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
