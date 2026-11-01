package __PKG__.core.network

import __PKG__.core.network.model.UserDto
import retrofit2.http.GET

interface StarterApi {
    @GET("users")
    suspend fun users(): List<UserDto>
}
