package __PKG__.core.data.repository

import __PKG__.core.data.mapper.toDomain
import __PKG__.core.domain.repository.HomeRepository
import __PKG__.core.model.ResultValue
import __PKG__.core.model.User
import __PKG__.core.network.datasource.UserRemoteDataSource
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import javax.inject.Inject

/**
 * Única implementación de HomeRepository: orquesta red y caché y no expone tipos internos.
 */
class HomeRepositoryImpl @Inject constructor(
    private val remote: UserRemoteDataSource,
) : HomeRepository {

    override fun observeUsers(): Flow<List<User>> = flow {
        remote.fetchUsers()
            .onSuccess { list -> emit(list.map { dto -> dto.toDomain() }) }
    }

    override suspend fun refreshUsers(): ResultValue<List<User>> =
        remote.fetchUsers().fold(
            onSuccess = { list -> ResultValue.Success(list.map { dto -> dto.toDomain() }) },
            onFailure = { error -> ResultValue.Error(error, error.message) },
        )
}
