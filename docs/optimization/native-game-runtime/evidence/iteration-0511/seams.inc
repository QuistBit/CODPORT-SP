/* Synthetic registry and host services. The real drop implementation
 * still owns placement, item selection, lifetime, receipts and the queue. */
static int test_registry(cod1AmmoRegistryReceipt_t*);
static int test_current(const cod1AmmoRegistryReceipt_t*);
static int test_registration(const cod1AmmoRegistryReceipt_t*,int,cod1WeaponRegistrationReceipt_t*,
                             char*,size_t,int(*)(void*),void*);
static int test_find(const char*);
static const cwDef_t *test_get(int);
static int test_number(const cwDef_t*,const char*);
static int test_wp(int);
static int test_family(int);
static int test_model(const cod1ModelResourceReference_t*,cod1ModelResourceReference_t*);
static void test_config(int,char*,int);
static void test_link(gentity_t*);
static gentity_t*test_spawn(void);
static void test_free(gentity_t*);
static int test_draw(void);
#define CAR_Build test_registry
#define CAR_Current test_current
#define CW_Get test_get
#define CW_Find test_find
#define CW_Number test_number
#define CW_FamilyRoot test_family
#define CW_Count() (1)
#define CW_WeaponRoot test_wp
#define G_Cod1ReadWeaponRegistration test_registration
#define trap_Cod1ModelResourceReference test_model
#define trap_GetConfigstring test_config
#define trap_LinkEntity test_link
#define G_Spawn test_spawn
#define G_FreeEntity test_free
#define rand test_draw
