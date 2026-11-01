package __PKG__.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import __PKG__.core.database.dao.UserDao
import __PKG__.core.database.entity.UserEntity

@Database(entities = [UserEntity::class], version = 1, exportSchema = false)
abstract class StarterDatabase : RoomDatabase() {
    abstract fun userDao(): UserDao
}
