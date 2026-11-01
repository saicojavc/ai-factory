package __PKG__.core.database.dao

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import __PKG__.core.database.entity.UserEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface UserDao {
    @Query("SELECT * FROM users")
    fun observeUsers(): Flow<List<UserEntity>>

    @Upsert
    suspend fun upsertAll(users: List<UserEntity>)
}
