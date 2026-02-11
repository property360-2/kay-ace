from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Transaction, Category
from .forms import TransactionForm, CategoryForm
from audit.models import ActivityLog
from django.db.models import Q
from django.utils import timezone

@login_required
def transaction_list(request):
    query = request.GET.get('q')
    type_filter = request.GET.get('type')
    category_filter = request.GET.get('category')
    
    transactions = Transaction.objects.filter(user=request.user)
    
    if query:
        transactions = transactions.filter(description__icontains=query)
    if type_filter:
        transactions = transactions.filter(type=type_filter)
    if category_filter:
        transactions = transactions.filter(category_id=category_filter)
        
    categories = Category.objects.filter(user=request.user)
    
    return render(request, 'transactions/list.html', {
        'transactions': transactions,
        'categories': categories
    })

@login_required
def transaction_create(request):
    initial_type = request.GET.get('type', 'EXPENSE')
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            
            ActivityLog.objects.create(
                user=request.user,
                action="Created Transaction",
                details=f"Added {transaction.type}: {transaction.amount} ({transaction.category.name})"
            )
            
            messages.success(request, "Transaction recorded successfully.")
            return redirect('dashboard')
    else:
        form = TransactionForm(user=request.user, initial={
            'type': initial_type, 
            'date': timezone.now().date()
        })
        
    return render(request, 'transactions/form.html', {'form': form, 'title': 'Add Transaction'})

@login_required
def transaction_edit(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=request.user,
                action="Updated Transaction",
                details=f"Modified transaction {transaction.id}"
            )
            messages.success(request, "Transaction updated successfully.")
            return redirect('transaction_list')
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    
    return render(request, 'transactions/form.html', {'form': form, 'title': 'Edit Transaction'})

@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        ActivityLog.objects.create(
            user=request.user,
            action="Deleted Transaction",
            details=f"Removed {transaction.type}: {transaction.amount}"
        )
        transaction.delete()
        messages.success(request, "Transaction deleted.")
        return redirect('transaction_list')
    return render(request, 'transactions/delete_confirm.html', {'transaction': transaction})

@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'transactions/category_list.html', {'categories': categories})

@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, "Category created successfully.")
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'transactions/category_form.html', {'form': form, 'title': 'Create Category'})

@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        if category.transactions.exists():
            messages.error(request, "Cannot delete category with existing transactions.")
        else:
            category.delete()
            messages.success(request, "Category deleted.")
        return redirect('category_list')
    return render(request, 'transactions/category_delete_confirm.html', {'category': category})
