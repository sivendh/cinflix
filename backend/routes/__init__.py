"""Route registration for Flask-RESTful API."""

from flask_restful import Api

from routes.admin_routes import AdminDashboardResource
from routes.auth_routes import (
    LoginResource,
    MeResource,
    PreferencesResource,
    ProfileUpdateResource,
    RegisterResource,
)
from routes.discussion_routes import (
    DiscussionDetailResource,
    DiscussionListResource,
    DiscussionReplyDetailResource,
    DiscussionReplyListResource,
    DiscussionVoteResource,
)
from routes.list_routes import (
    CustomListCollectionResource,
    CustomListDetailResource,
    CustomListMovieItemResource,
    CustomListMoviesResource,
)
from routes.movie_routes import (
    GenreListResource,
    LanguageListResource,
    MovieDetailResource,
    MovieListResource,
    MovieSurpriseResource,
)
from routes.room_routes import (
    WatchRoomDetailResource,
    WatchRoomJoinResource,
    WatchRoomListResource,
    WatchRoomNominateResource,
    WatchRoomSuggestResource,
    WatchRoomVoteResource,
    WatchRoomWatchResource,
)
from routes.search_routes import QuickSearchResource
from routes.user_movie_routes import (
    BlendRecommendationsResource,
    PromptRecommendationsResource,
    RecommendationsResource,
    RecommendationEventResource,
    TogetherRecommendationsResource,
    UserMovieStateResource,
    UserStatsResource,
    WatchedResource,
    WatchlistResource,
)


def register_routes(api: Api) -> None:
    """Register all API resources on the Flask-RESTful Api instance."""
    api.add_resource(RegisterResource, "/api/auth/register")
    api.add_resource(LoginResource, "/api/auth/login")
    api.add_resource(MeResource, "/api/auth/me")
    api.add_resource(ProfileUpdateResource, "/api/auth/profile")
    api.add_resource(PreferencesResource, "/api/auth/preferences")

    api.add_resource(GenreListResource, "/api/genres")
    api.add_resource(LanguageListResource, "/api/languages")
    api.add_resource(MovieListResource, "/api/movies")
    api.add_resource(MovieSurpriseResource, "/api/movies/surprise")
    api.add_resource(MovieDetailResource, "/api/movies/<int:movie_id>")

    api.add_resource(WatchlistResource, "/api/user/watchlist")
    api.add_resource(WatchedResource, "/api/user/watched")
    api.add_resource(UserMovieStateResource, "/api/user/movies/<int:movie_id>")
    api.add_resource(UserStatsResource, "/api/user/stats")
    api.add_resource(RecommendationsResource, "/api/recommendations")
    api.add_resource(RecommendationEventResource, "/api/recommendations/events")
    api.add_resource(PromptRecommendationsResource, "/api/recommendations/prompt")
    api.add_resource(BlendRecommendationsResource, "/api/recommendations/blend")
    api.add_resource(
        TogetherRecommendationsResource, "/api/recommendations/together"
    )

    api.add_resource(CustomListCollectionResource, "/api/lists")
    api.add_resource(CustomListDetailResource, "/api/lists/<int:list_id>")
    api.add_resource(CustomListMoviesResource, "/api/lists/<int:list_id>/movies")
    api.add_resource(
        CustomListMovieItemResource,
        "/api/lists/<int:list_id>/movies/<int:movie_id>",
    )

    api.add_resource(AdminDashboardResource, "/api/admin/dashboard")

    api.add_resource(WatchRoomListResource, "/api/rooms")
    api.add_resource(WatchRoomJoinResource, "/api/rooms/join")
    api.add_resource(WatchRoomDetailResource, "/api/rooms/<string:code>")
    api.add_resource(
        WatchRoomSuggestResource, "/api/rooms/<string:code>/suggest"
    )
    api.add_resource(
        WatchRoomNominateResource, "/api/rooms/<string:code>/movies"
    )
    api.add_resource(
        WatchRoomVoteResource,
        "/api/rooms/<string:code>/movies/<int:movie_id>/vote",
    )
    api.add_resource(
        WatchRoomWatchResource,
        "/api/rooms/<string:code>/movies/<int:movie_id>/watch",
    )

    api.add_resource(DiscussionListResource, "/api/discussions")
    api.add_resource(
        DiscussionDetailResource, "/api/discussions/<int:thread_id>"
    )
    api.add_resource(
        DiscussionVoteResource, "/api/discussions/<int:thread_id>/vote"
    )
    api.add_resource(
        DiscussionReplyListResource, "/api/discussions/<int:thread_id>/replies"
    )
    api.add_resource(
        DiscussionReplyDetailResource,
        "/api/discussions/replies/<int:reply_id>",
    )

    api.add_resource(QuickSearchResource, "/api/search")
