package __PKG__.core.domain.usecase

import __PKG__.core.domain.repository.HomeRepository
import __PKG__.core.model.ResultValue
import __PKG__.core.model.User
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class GetUsersUseCaseTest {

    private val users = listOf(User("1", "Ada", "ada@example.com"))

    private val repository = object : HomeRepository {
        override fun observeUsers() = flowOf(users)
        override suspend fun refreshUsers(): ResultValue<List<User>> = ResultValue.Success(users)
    }

    private val useCase = GetUsersUseCase(repository, StandardTestDispatcher())

    @Test
    fun `devuelve los usuarios del repositorio`() = runTest {
        val result = useCase()
        assertTrue(result is ResultValue.Success)
        assertEquals(users, (result as ResultValue.Success).data)
    }
}
