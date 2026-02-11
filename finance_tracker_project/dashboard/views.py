from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from transactions.models import Transaction, Category
from django.db.models import Sum
from django.utils import timezone
import datetime

@login_required
def dashboard_view(request):
    user = request.user
    today = timezone.now().date()
    first_day_of_month = today.replace(day=1)
    
    # Financial Stats
    all_transactions = Transaction.objects.filter(user=user)
    
    total_income = all_transactions.filter(type='INCOME').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = all_transactions.filter(type='EXPENSE').aggregate(Sum('amount'))['amount__sum'] or 0
    current_balance = total_income - total_expense
    
    # Monthly Stats
    monthly_transactions = all_transactions.filter(date__gte=first_day_of_month)
    monthly_income = monthly_transactions.filter(type='INCOME').aggregate(Sum('amount'))['amount__sum'] or 0
    monthly_expense = monthly_transactions.filter(type='EXPENSE').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Recent Transactions
    recent_transactions = all_transactions.order_by('-date', '-created_at')[:5]
    
    # Category Breakdown for expenses
    category_breakdown = (
        Transaction.objects.filter(user=user, type='EXPENSE', date__gte=first_day_of_month)
        .values('category__name', 'category__icon')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    
    context = {
        'current_balance': current_balance,
        'monthly_income': monthly_income,
        'monthly_expense': monthly_expense,
        'recent_transactions': recent_transactions,
        'category_breakdown': category_breakdown,
        'savings_rate': round(((monthly_income - monthly_expense) / monthly_income * 100), 1) if monthly_income > 0 else 0
    }
    
    return render(request, 'dashboard/index.html', context)
