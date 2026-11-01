package __PKG__.core.network.datasource

import __PKG__.core.network.StarterApi
import __PKG__.core.network.model.UserDto
import javax.inject.Inject

class UserRemoteDataSource @Inject constructor(private val api: StarterApi) {
    suspend fun fetchUsers(): Result<List<UserDto>> = runCatching { api.users() }
}
