from django.shortcuts import render,redirect
from django.http import JsonResponse
from .models import usertable
from .models import Query
import re

#multiple string based name with multiple spaces
expression_full=r"^[a-zA-Z]+(\s[a-zA-Z]+)*\s[a-zA-Z]+$"
date_range = r'\b\d{4}-\d{4}\b'
#single name with no space
expression_single=r"^[a-zA-Z]+$"
#single number 
expression_number=r"^[0-9]+$"
#function for matching expression that return t/f based on condition

def match_expression(expression,string_data):
    string_data= re.sub(r'\s+', ' ', string_data).strip()
    return bool(re.match(expression,string_data))

def user_view(request):
    usr=usertable.objects.all()
    return render(request,'usertable/user_view.html',{'usr':usr})

def user_delete(request,pk):
    usr=usertable.objects.get(pk=pk)
    if request.method=='POST':
        usr.delete()
        return redirect('user_table:view_user')
    return render(request,'usertable/user_delete.html')


def new_query(request):
    """Simple page to submit a new query."""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        title = request.POST.get('title')
        message = request.POST.get('message')

        # try to link to existing user
        user = None
        if email:
            user = usertable.objects.filter(email=email).first()

        Query.objects.create(user=user, title=title or 'No title', message=message or '')
        return render(request, 'usertable/query_submitted.html', {'title': title})

    return render(request, 'usertable/new_query.html')


def query_list(request):
    """List all queries for admins/staff."""
    queries = Query.objects.all()
    return render(request, 'usertable/query_list.html', {'queries': queries})


def query_detail(request, pk):
    q = Query.objects.get(pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        remark = request.POST.get('remark')
        if status in dict(Query.STATUS_CHOICES):
            q.status = status
        if remark is not None:
            q.remark = remark
        q.save()
        return redirect('user_table:query_detail', pk=q.pk)

    return render(request, 'usertable/query_detail.html', {'query': q})
