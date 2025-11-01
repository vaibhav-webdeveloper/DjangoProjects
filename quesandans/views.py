from django.shortcuts import render, redirect
from django.db import connection

def home(request):
    return render(request, 'quesandans/home.html')

def qna_panel(request):
    user=request.session.get('user',0)
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "add":
            sub = request.POST.get("sub")    
            qno = int(request.POST.get("qno"))
            q = request.POST.get("question") 
            op1 = request.POST.get("o1") 
            op2 = request.POST.get("o2") 
            op3 = request.POST.get("o3") 
            op4 = request.POST.get("o4")
            ca = request.POST.get("correct")

            q1 = "INSERT INTO ques_ans (sub, qno, q, op1, op2, op3, op4, ca) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"
            data = (sub, qno, q, op1, op2, op3, op4, ca)

            with connection.cursor() as cur:
                cur.execute(q1, data)
                connection.commit()

            return redirect('qna_panel')

        elif action == "update":
            sub = request.POST.get("sub")    
            qno = int(request.POST.get("qno"))
            q = request.POST.get("question") 
            op1 = request.POST.get("o1") 
            op2 = request.POST.get("o2") 
            op3 = request.POST.get("o3") 
            op4 = request.POST.get("o4")
            ca = request.POST.get("correct")

            q3 = "UPDATE ques_ans SET sub=%s, q=%s, op1=%s, op2=%s, op3=%s, op4=%s, ca=%s WHERE qno=%s"
            data = (sub, q, op1, op2, op3, op4, ca, qno)

            with connection.cursor() as cur:
                cur.execute(q3, data)
                connection.commit()

            return redirect('qna_panel')

        elif action == "delete":
            sub = request.POST.get("sub")
            qno = request.POST.get("qno")

            if sub and qno:
                q2 = "DELETE FROM ques_ans WHERE sub = %s AND qno = %s"
                data = (sub, qno)
                with connection.cursor() as cur:
                    cur.execute(q2, data)
                    connection.commit()

            return redirect('qna_panel')

    

        elif action == "display":
            sub = request.POST.get("sub")
            questions = []

            if sub:
                with connection.cursor() as cur:
                    q4 = "SELECT * FROM ques_ans WHERE sub=%s"
                    d = (sub,)
                    cur.execute(q4, d)
                    data = cur.fetchall()
                    column = [col[0] for col in cur.description]
                    questions = [dict(zip(column, row)) for row in data]  # ✅ correct structure

            return render(request, 'quesandans/qna_panel.html', {'sub': sub, 'questions': questions})

    return render(request, 'quesandans/qna_panel.html',{'u':user})   


def startquiz(request):
    if request.method == "POST":
        sub = request.POST.get("sub")
        
        with connection.cursor() as cur:
            cur.execute("SELECT * FROM ques_ans WHERE sub=%s ORDER BY qno", (sub,))
            data = cur.fetchall()
            columns = [col[0] for col in cur.description]
            questions = [dict(zip(columns, row)) for row in data]

        # Store in session
        request.session['questions'] = questions
        request.session['current_q'] = 0
        request.session['answers'] = {}
        request.session['subject'] = sub

        return redirect('quiz_question')

    return render(request, 'quesandans/startquiz.html')


def quiz_question(request):
    questions = request.session.get('questions', [])
    current_q = request.session.get('current_q', 0)
    answers = request.session.get('answers', {})

    # Handle form submission
    if request.method == "POST":
        selected_answer = request.POST.get('answer')
        qno = questions[current_q]['qno']
        answers[str(qno)] = selected_answer
        request.session['answers'] = answers

        current_q += 1
        request.session['current_q'] = current_q

        # If finished
        if current_q >= len(questions):
            return redirect('quiz_result')

    # Display current question
    if current_q < len(questions):
        question = questions[current_q]
        return render(request, 'quesandans/quizques.html', {
            'question': question,
            'q_index': current_q + 1,
            'total': len(questions),
            'subject': request.session.get('subject', '')
        })
    else:
        return redirect('quiz_result')


def quiz_result(request):
    questions = request.session.get('questions', [])
    answers = request.session.get('answers', {})

    score = 0
    for q in questions:
        qno = str(q['qno'])
        if answers.get(qno) == q['ca']:
            score += 1

    total = len(questions)

    return render(request, 'quesandans/result.html', {
        'score': score,
        'total': total,
        'subject': request.session.get('subject', '')
    })


def student_login(request):
    if request.method == "POST":
        sid = request.POST.get("sid")
        pw = request.POST.get("pass")

        if sid:
            stid = int(sid)

            with connection.cursor() as cur:
                cur.execute('SELECT Password FROM students WHERE Sid = %s', (stid,))
                row = cur.fetchone()

                if row:
                    Password = row[0]
                    if pw == Password:
                        return redirect('sq')

            return render(request, 'quesandans/student_login.html', {'error': 'Invalid Student ID or Password'})
        else:
            return render(request, 'quesandans/student_login.html', {'error': 'Please enter Student ID'})

    return render(request, 'quesandans/student_login.html')


def faculty_login(request):
    if request.method == "POST":
        fid = request.POST.get("fid")
        pw = request.POST.get("pass")

        with connection.cursor() as cur:
                cur.execute('SELECT * FROM teachers WHERE Fid = %s and password=%s', (fid,pw))
                row = cur.fetchone()

                if row:
                    request.session['user']=fid
                    return redirect('qna_panel')

                else:
                    #return render(request, 'quesandans/faculty_login.html', {'error': 'Please enter Student ID'})
                    return render(request, 'quesandans/faculty_login.html', {'error': 'Invalid Student ID or Password'})
             

    return render(request, 'quesandans/faculty_login.html')
