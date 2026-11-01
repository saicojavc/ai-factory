package __PKG__.core.domain.usecase

import __PKG__.core.common.di.IoDispatcher
import __PKG__.core.domain.repository.HomeRepository
import __PKG__.core.model.ResultValue
import __PKG__.core.model.User
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flowOn
import javax.inject.Inject

/** Los casos de uso son la única puerta de entrada del feature al dominio. */
class GetUsersUseCase @Inject constructor(
    private val repository: HomeRepository,
    @IoDispatcher private val dispatcher: CoroutineDispatcher,
) {
    fun observe(): Flow<List<User>> = repository.observeUsers().flowOn(dispatcher)

    suspend operator fun invoke(): ResultValue<List<User>> = repository.refreshUsers()
}
