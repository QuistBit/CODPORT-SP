"""Fail closed when an isolated VM fixture asks for owners outside its host."""

# Keep the real WIP VM, including its native selection code, in the link.
# No placed actor may reach these readers in an isolated
# Actor command, an expression or a private vehicle scene.
NO_PLACED_ACTOR = r"""
#include <stdio.h>
#include <stdlib.h>
#define UNEXPECTED_READER() do { fprintf(stderr,"unexpected reader %s\n",__func__); abort(); } while(0)
int G_Cod1PlacedActorReader(const GscEntityExecutionCertificate *owner){UNEXPECTED_READER();}
"""

NO_PLACED = NO_PLACED_ACTOR + r"""
int G_Cod1PlacedMapRead(GscMapExecutionCertificate map){UNEXPECTED_READER();}
"""

# No Actor animation namespace is provided by either of these hosts.
NO_ANIMATION = r"""
int G_Cod1ProgramActivation(const GscMapExecutionCertificate *developer,int *native){UNEXPECTED_READER();}
int G_Cod1NativeActorReader(const GscEntityHost *e,const GscEntityRef *q,const GscReadOnlyContext *s){UNEXPECTED_READER();}
int G_Cod1NativeActorClassifier(const GscEntityFieldHost *f,const GscEntityHost *e,
                               const GscEntityRef *q,const GscReadOnlyContext *s){UNEXPECTED_READER();}
int G_Cod1NativeAnimationFrame(const GscReadOnlyContext *s){UNEXPECTED_READER();}
int G_Cod1NativeAnimationCohort(GscMapExecutionCertificate m){UNEXPECTED_READER();}
int G_Cod1PlacedExpressionCohort(const GscSessionActorBootstrapHost *h){UNEXPECTED_READER();}
int G_Cod1NativeAnimationPair(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                              GscMapExecutionCertificate b,GscDeveloperAfterProgram after){UNEXPECTED_READER();}
int G_Cod1NativeProgramReader(int (*current)(void *,uint64_t,uint64_t),void *user){UNEXPECTED_READER();}
int G_Cod1ProgramValuesActive(void){UNEXPECTED_READER();}
int G_Cod1NamespaceProgramValues(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                                 GscMapExecutionCertificate b,cod1ProgramValues_t *values){UNEXPECTED_READER();}
int G_Cod1NamespaceDeveloperValues(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                                   GscMapExecutionCertificate b,GscDeveloperAfterProgram after,
                                   const cod1ProgramValues_t *values){UNEXPECTED_READER();}
const R243StanceHost *R243GameStanceHost(void){UNEXPECTED_READER();}
const R243ActorFloatHost *R243GameActorFloatHost(void){UNEXPECTED_READER();}
"""
