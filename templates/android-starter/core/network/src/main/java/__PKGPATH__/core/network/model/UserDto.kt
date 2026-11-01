package __PKG__.core.network.model

/** DTO: refleja el JSON y nunca sale de :core:network. */
data class UserDto(
    val id: String,
    val name: String,
    val email: String,
)
