package __PKG__.core.data.mapper

import __PKG__.core.model.User
import __PKG__.core.network.model.UserDto

/** Único sitio donde un DTO se convierte en modelo de dominio. */
fun UserDto.toDomain(): User = User(id = id, name = name, email = email)
