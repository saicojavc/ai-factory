package __PKG__.core.domain.repository

import __PKG__.core.model.ResultValue
import __PKG__.core.model.User
import kotlinx.coroutines.flow.Flow

/** Contrato del dominio; la implementación vive en :core:data. */
interface HomeRepository {
    fun observeUsers(): Flow<List<User>>
    suspend fun refreshUsers(): ResultValue<List<User>>
}
