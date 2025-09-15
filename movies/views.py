from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, Review
from django.contrib.auth.decorators import login_required
# Create your views here.

def index(request):
    search_term = request.GET.get('search')
    if search_term:
        movies = Movie.objects.filter(name__icontains=search_term)
    else:
        movies = Movie.objects.all()
    template_data = {}
    if request.user.is_authenticated and 'favorites' in request.GET:
        movies = movies.filter(reviews__user=request.user, reviews__favorite=True)
    template_data['title'] = 'Movies'
    template_data['movies'] = movies
    return render(request, 'movies/index.html',
                  {'template_data': template_data})

def show(request, id):
    movie = Movie.objects.get(id = id)
    reviews = Review.objects.filter(movie=movie)
    if request.user.is_authenticated:
        review = Review.objects.filter(movie=movie, user=request.user).first()
    template_data = {}
    template_data['title'] = movie.name
    template_data['movie'] = movie
    template_data['reviews'] = reviews
    return render(request, 'movies/show.html', {'template_data' : template_data})

def create_review(request, id):
    movie = get_object_or_404(Movie, id=id)
    if request.method == "POST":
        comment = request.POST.get("comment", "")
        like = "like" in request.POST  # checkbox handling
        if comment != "":
            review = Review.objects.create(
                comment=comment,
                movie=movie,
                user=request.user,
                like=like,
            )
            return redirect("movies.show", id=id)
    return redirect("movies.show", id=id)

@login_required
def edit_review(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)
    review, created = Review.objects.get_or_create(movie=movie, user=request.user)

    if request.method == 'POST':
        review.comment = request.POST.get('comment', '')
        review.like = request.POST.get('like') == 'on'
        review.favorite = request.POST.get('favorite') == 'on'
        review.save()

        messages.success(request, "Review updated.")
        return redirect('movies:show', movie_id=movie.id)

    return render(request, 'movies/edit_review.html', {'movie': movie, 'review': review})


@login_required
def delete_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect('movies.show', id=id)